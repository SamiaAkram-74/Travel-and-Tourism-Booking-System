/* Module 5 — live estimate and simple availability lookup. */
document.addEventListener('DOMContentLoaded', () => {
  const form = document.querySelector('#checkout-form');
  const format = n => 'PKR ' + n.toLocaleString('en-PK');
  if (form) {
    const start=form.elements.start_date, end=form.elements.end_date, qty=form.elements.quantity;
    const status=document.querySelector('#availability-status');
    let requestNumber=0;
    function nights() { return end ? Math.round((Date.parse(end.value)-Date.parse(start.value))/86400000) : 1; }
    function update() {
      const count=Number(qty.value), days=nights();
      const rate=Number(form.elements.option.selectedOptions[0].dataset.price);
      const valid=Number.isInteger(count)&&count>=1&&count<=10&&days>=1&&days<=30;
      if(end) {
        if(start.value){
          const d=new Date(start.value+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+1);end.min=d.toISOString().slice(0,10);
        }
        end.setCustomValidity(end.value&&!(days>=1&&days<=30)?'Choose 1–30 nights.':'');
        document.querySelector('#summary-nights').textContent=days>=1&&days<=30?days:'—';
      }
      const subtotal=rate*count*days;
      const discount=form.elements.coupon.value.trim().toUpperCase()===form.dataset.promo?Math.floor(subtotal*Number(form.dataset.discount)/100):0;
      document.querySelector('#rate-label').textContent=format(rate)+(end?' / room/night':' / person');
      document.querySelector('#summary-quantity').textContent=count||'—';
      document.querySelector('#summary-subtotal').textContent=valid?format(subtotal):'—';
      document.querySelector('#summary-discount').textContent=valid?format(discount):'—';
      document.querySelector('#summary-total').textContent=valid?format(subtotal-discount):'—';
    }
    async function checkAvailability() {
      const token=++requestNumber;
      if(!start.value||(end&&(!end.value||nights()<1||nights()>30))){
        status.textContent='Choose valid dates to check availability.';return;
      }
      status.textContent='Checking availability…';
      const params=new URLSearchParams({start_date:start.value,end_date:end?end.value:''});
      try{
        const response=await fetch(form.dataset.availability+'?'+params);
        const data=await response.json();
        if(token!==requestNumber)return;
        status.textContent=response.ok?data.remaining+' available for the selected date(s).':data.error;
      }catch(err){if(token===requestNumber)status.textContent='Availability will be checked at confirmation.';}
    }
    form.addEventListener('input',update);
    start.addEventListener('change',checkAvailability);
    if(end)end.addEventListener('change',checkAvailability);
    update();checkAvailability();
  }
  document.querySelectorAll('[data-cancel]').forEach(form => form.addEventListener('submit', event => {
    if (!window.confirm('Cancel this reservation?')) event.preventDefault();
  }));
  document.querySelector('[data-print]')?.addEventListener('click', () => window.print());
});
