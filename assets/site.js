(function(){
  var MSG={en:'Your email application is opening with the request addressed to our export desk.',
    fr:"Votre messagerie s'ouvre avec la demande adressée à notre service export.",
    ar:'سيتم فتح تطبيق البريد مع توجيه الطلب إلى قسم التصدير.'};
  document.querySelectorAll('form').forEach(function(f){
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var d=new FormData(f),g=function(k){return String(d.get(k)||'')},subject,lines;
      if(f.dataset.kind==='textile'){
        subject='Production enquiry — '+(g('product')||'apparel')+' — '+g('company');
        lines=['Name: '+g('name'),'Company: '+g('company'),'Business email: '+g('email'),'Country: '+g('market'),
          'Product type: '+g('product'),'Estimated quantity per style: '+g('quantity'),'Target delivery date: '+g('delivery'),'',g('message')];
      }else{
        subject='B2B enquiry — '+g('brand')+' — '+g('company');
        lines=['Name: '+g('name'),'Company: '+g('company'),'Business email: '+g('email'),'Country / market: '+g('market'),
          'Interested brand: '+g('brand'),'',g('message')];
      }
      var p=f.querySelector('.success');
      if(!p){p=document.createElement('p');p.className='success';f.appendChild(p)}
      p.textContent=MSG[document.documentElement.lang]||MSG.en;
      window.location.href='mailto:info@bosphoindustries.com?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(lines.join('\n'));
    });
  });
})();
