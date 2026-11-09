(() => {
  const filters=document.querySelectorAll('[data-filter]');
  filters.forEach(btn=>btn.addEventListener('click',()=>{
    const v=btn.dataset.filter;
    filters.forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));
    document.querySelectorAll('.card[data-cat]').forEach(c=>{c.hidden=v!=='all'&&c.dataset.cat!==v;});
  }));
  const channelNames={khampha:'KHÁM PHÁ',quansu:'QUÂN SỰ'};
  const fallback=(target,key)=>{target.innerHTML='<div class="note">Chưa có URL video công khai được xác nhận trong thư viện. Các bài viết về chủ đề đã có ở mục bên dưới. Video mới sẽ được nhúng tại đây sau khi có link chính thức.</div>';};
  fetch('data/videos.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('Video data unavailable');return r.json()}).then(data=>{
    ['khampha','quansu'].forEach(key=>{
      const target=document.getElementById('videos-'+key);if(!target)return;target.innerHTML='';
      const entries=(data.videos||[]).filter(v=>v.channel===key&&/^[A-Za-z0-9_-]{11}$/.test(v.id)&&v.public===true);
      if(!entries.length)fallback(target,key);
      entries.slice(0,8).forEach(v=>{
        const wrapper=document.createElement('div');wrapper.className='videoCard';
        const title=document.createElement('strong');title.textContent=v.title||'Video PHUCVIA';
        const a=document.createElement('a');a.href='https://www.youtube.com/watch?v='+v.id;a.target='_blank';a.rel='noopener noreferrer';a.textContent='▶ Xem video công khai';a.style.color='#f6c889';
        const play=document.createElement('iframe');play.className='embed';play.loading='lazy';play.title='Video '+(v.title||channelNames[key]);play.referrerPolicy='strict-origin-when-cross-origin';play.allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';play.allowFullscreen=true;play.src='https://www.youtube-nocookie.com/embed/'+v.id;
        wrapper.append(title,play,a);target.appendChild(wrapper);
      });
      const cfg=data.channels&&data.channels[key];
      // A YouTube uploads playlist automatically updates when a verified public Channel ID is supplied.
      if(cfg&&/^UC[A-Za-z0-9_-]{22}$/.test(cfg.channelId||'')){
        const holder=document.getElementById('playlist-'+key);
        const h=document.createElement('h4');h.textContent='Video mới từ kênh';
        const f=document.createElement('iframe');f.className='embed';f.loading='lazy';f.title='Danh sách video mới '+channelNames[key];f.allow='accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture';f.allowFullscreen=true;f.src='https://www.youtube-nocookie.com/embed/videoseries?list=UU'+cfg.channelId.slice(2);
        holder.append(h,f);
      }
    });
  }).catch(()=>['khampha','quansu'].forEach(k=>{const e=document.getElementById('videos-'+k);if(e)fallback(e,k);}));
})();
