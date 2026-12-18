"""Integration tests use a temporary database and never change travel.db."""
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path
from datetime import date, timedelta
from app import create_app

class TravelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name) / 'test.db')
        self.app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only-key', 'DATABASE': self.db_path})
        self.client = self.app.test_client()
        self.start = (date.today()+timedelta(days=10)).isoformat()
        self.end = (date.today()+timedelta(days=13)).isoformat()

    def tearDown(self):
        self.tmp.cleanup()

    def post(self, url, values, page=None, client=None, follow=False):
        client = client or self.client
        client.get(page or url)
        with client.session_transaction() as session:
            values = {**values, '_csrf': session['_csrf']}
        return client.post(url, data=values, follow_redirects=follow)

    def register(self, email='student@example.com', client=None):
        return self.post('/auth/register', {'name':'Student Tester','email':email, 'password':'safe-password-123','confirm_password':'safe-password-123'},client=client)

    def login(self, email='student@example.com', client=None):
        return self.post('/auth/login', {'email':email,'password':'safe-password-123'},client=client)

    def create_booking(self, service, item=1, quantity=2, client=None, start=None,end=None):
        return self.post(f'/bookings/checkout/{service}/{item}', {'start_date':start or self.start, 'end_date':end or self.end,'quantity':quantity},client=client)

    def db_row(self, query, args=()):
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute(query,args).fetchone()

    def test_public_routes_and_assets(self):
        for path in ['/', '/auth/register','/auth/login','/destinations/','/destinations/1','/hotels/','/hotels/1','/transportation/flights','/transportation/flights/1','/static/css/style.css','/static/js/main.js','/static/images/hunza-hero.jpg']:
            with self.subTest(path=path):
                with self.client.get(path) as response:
                    self.assertEqual(response.status_code,200)
        self.assertEqual(self.client.get('/destinations/999').status_code,404)
        self.assertEqual(self.client.get('/hotels/999').status_code,404)
        self.assertEqual(self.client.get('/transportation/flights/999').status_code,404)
        self.assertEqual(self.client.get('/bookings/').status_code,302)

    def test_search_filters(self):
        r=self.client.get('/destinations/?q=Hunza')
        self.assertIn(b'Hunza Valley Escape',r.data)
        self.assertNotIn(b'Lahore Heritage Walk',r.data)
        r=self.client.get('/hotels/?stars=5')
        self.assertIn(b'Sea Breeze Suites',r.data)
        self.assertNotIn(b'Summit View Lodge',r.data)
        r=self.client.get('/transportation/flights?origin=Islamabad&destination=Skardu')
        self.assertIn(b'NA303',r.data)
        self.assertNotIn(b'NA101',r.data)

    def test_account_profile_and_logout(self):
        self.assertEqual(self.register().status_code,302)
        self.assertIn(b'already been registered',self.register().data)
        self.assertNotEqual(self.db_row('SELECT password_hash FROM users WHERE role="customer"')[0],'safe-password-123')
        self.assertIn(b'Incorrect email or password',self.post('/auth/login',{'email':'student@example.com','password':'wrong'}).data)
        self.assertEqual(self.login().status_code,302)
        self.assertEqual(self.client.get('/auth/profile').status_code,200)
        self.assertEqual(self.post('/auth/profile',{'name':'Updated Name','email':'student@example.com'}).status_code,302)
        self.assertEqual(self.db_row('SELECT name FROM users WHERE role="customer"')[0],'Updated Name')
        self.assertEqual(self.post('/auth/logout',{},page='/').status_code,302)
        self.assertEqual(self.client.get('/auth/profile').status_code,302)

    def test_tour_hotel_and_flight_totals(self):
        self.register(); self.login()
        for service,total in [('tour',48000),('hotel',53400),('flight',23000)]:
            r=self.create_booking(service)
            self.assertEqual(r.status_code,302)
            self.assertIn(b'Booking confirmed',self.client.get(r.location).data)
            self.assertEqual(self.db_row('SELECT total_price FROM bookings WHERE service_type=?',(service,))[0],total)
        page=self.client.get('/bookings/').data
        for title in [b'Hunza Valley Escape',b'Summit View Lodge',b'Northern Air']:
            self.assertIn(title,page)
        self.assertEqual(self.db_row('SELECT COUNT(*) FROM bookings')[0],3)

    def test_availability_and_cancellation(self):
        self.register(); self.login()
        self.assertEqual(self.create_booking('hotel',quantity=10).status_code,302)
        overlapping=(date.today()+timedelta(days=11)).isoformat()
        self.assertIn(b'Only 2 available',self.create_booking('hotel',quantity=3,start=overlapping).data)
        self.assertEqual(self.post('/bookings/cancel/1',{},page='/bookings/').status_code,302)
        self.assertEqual(self.db_row('SELECT status FROM bookings WHERE id=1')[0],'Cancelled')
        self.assertEqual(self.create_booking('hotel',quantity=3,start=overlapping).status_code,302)

    def test_invalid_input_and_csrf(self):
        self.register(); self.login()
        self.assertEqual(self.client.post('/bookings/checkout/tour/1',data={'quantity':1}).status_code,400)
        self.assertIn(b'quantity between 1 and 10',self.create_booking('tour',quantity=0).data)
        self.assertIn(b'Select a date',self.create_booking('flight',start='2000-01-01').data)
        self.assertIn(b'Check-out must be after',self.create_booking('hotel',end=self.start).data)
        self.assertEqual(self.db_row('SELECT COUNT(*) FROM bookings')[0],0)

    def test_booking_access_control(self):
        self.register(); self.login(); self.create_booking('tour')
        second=self.app.test_client()
        self.register('other@example.com',client=second); self.login('other@example.com',client=second)
        self.assertEqual(second.get('/bookings/confirmation/1').status_code,404)
        self.assertEqual(self.post('/bookings/cancel/1',{},page='/bookings/',client=second).status_code,404)
        self.assertEqual(self.db_row('SELECT status FROM bookings WHERE id=1')[0],'Confirmed')


    def test_alternate_rates_coupon_and_availability(self):
        self.register();self.login()
        hotel=self.post('/bookings/checkout/hotel/1',{'start_date':self.start,'end_date':self.end,'quantity':2,'option':'Deluxe','coupon':'TRAVEL10'})
        self.assertEqual(hotel.status_code,302)
        self.assertEqual(self.db_row("SELECT booking_option,subtotal,discount,total_price FROM bookings WHERE service_type='hotel'"),('Deluxe',80100,8010,72090))
        flight=self.post('/bookings/checkout/flight/1',{'start_date':self.start,'quantity':2,'option':'Business'})
        self.assertEqual(flight.status_code,302)
        self.assertEqual(self.db_row("SELECT booking_option,total_price FROM bookings WHERE service_type='flight'"),('Business',34500))
        self.assertEqual(self.client.get(f'/bookings/availability/hotel/1?start_date={self.start}&end_date={self.end}').json['remaining'],10)
        self.assertIn(b'Invalid promo code',self.post('/bookings/checkout/tour/1',{'start_date':self.start,'quantity':1,'coupon':'INVALID'}).data)
        self.assertIn(b'valid booking option',self.post('/bookings/checkout/tour/1',{'start_date':self.start,'quantity':1,'option':'INVALID'}).data)

    def test_admin_rates_and_booking_overview(self):
        self.register();self.login()
        self.assertEqual(self.client.get('/bookings/admin').status_code,403)
        self.assertEqual(self.client.get('/destinations/manage/1').status_code,403)
        self.create_booking('tour',quantity=1)
        admin=self.app.test_client()
        r=self.post('/auth/login',{'email':'admin@explorevista.local','password':'VistaAdmin2026!'},client=admin)
        self.assertEqual(r.status_code,302)
        self.assertIn(b'PKR 24,000',admin.get('/bookings/admin').data)
        self.assertEqual(self.post('/destinations/manage/1',{'price':26000},client=admin).status_code,302)
        self.assertIn(b'PKR 26,000',self.client.get('/destinations/1').data)
        self.assertEqual(self.db_row("SELECT total_price FROM bookings WHERE id=1")[0],24000)
        self.assertEqual(self.post('/hotels/manage/1',{'price':9000,'alternate':14000},client=admin).status_code,302)
        self.assertEqual(self.db_row("SELECT price,deluxe_price FROM hotels WHERE id=1"),(9000,14000))
        self.assertEqual(self.post('/transportation/manage/1',{'price':12000,'alternate':18000},client=admin).status_code,302)
        self.post('/bookings/admin/cancel/1',{},page='/bookings/admin',client=admin)
        self.assertEqual(self.db_row('SELECT status FROM bookings WHERE id=1')[0],'Cancelled')

    def test_five_modules_five_tables_and_new_filters(self):
        from pathlib import Path
        modules={p.stem for p in (Path(__file__).resolve().parents[1]/'modules').glob('*.py') if p.name!='__init__.py'}
        self.assertEqual(modules,{'auth','destinations','hotels','transportation','bookings'})
        with sqlite3.connect(self.db_path) as db:
            tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
        self.assertEqual(tables,{'users','tours','hotels','flights','bookings'})
        self.assertIn(b'Lahore Heritage Walk',self.client.get('/destinations/?budget=10000').data)
        self.assertNotIn(b'Hunza Valley Escape',self.client.get('/destinations/?budget=10000').data)
        self.assertIn(b'Hilltop Guesthouse',self.client.get('/hotels/?budget=5000').data)
        self.assertNotIn(b'Summit View Lodge',self.client.get('/hotels/?budget=5000').data)
        self.assertIn(b'NA101',self.client.get('/transportation/flights?airline=Northern+Air').data)
        self.assertNotIn(b'SX202',self.client.get('/transportation/flights?airline=Northern+Air').data)

if __name__ == '__main__':
    unittest.main()
