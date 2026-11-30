(() => {
  const filters=document.querySelectorAll('[data-filter]');
  filters.forEach(btn=>btn.addEventListener('click',()=>{
    const v=btn.dataset.filter;
    filters.forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));
    document.querySelectorAll('.card[data-cat]').forEach(c=>{c.hidden=v!=='all'&&c.dataset.cat!==v;});
  }));
  const channelNames={khampha:'KHÁM PHÁ',quansu:'QUÂN SỰ'};
  const curatedArticles={'97FRYQcBO0g':'truoc-iphone-palm-handspring-lich-su-smartphone','3AffzPdZisI':'nikola-tesla-dong-dien-xoay-chieu-va-huyen-thoai'};
  const fallback=(target,key)=>{target.innerHTML='<div class="note">Chưa có URL video công khai được xác nhận trong thư viện. Các bài viết về chủ đề đã có ở mục bên dưới. Video mới sẽ được nhúng tại đây sau khi có link chính thức.</div>';};
  fetch('data/videos.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('Video data unavailable');return r.json()}).then(data=>{
    ['khampha','quansu'].forEach(key=>{
      const target=document.getElementById('videos-'+key);if(!target)return;target.innerHTML='';
      const entries=(data.videos||[]).filter(v=>v.channel===key&&/^[A-Za-z0-9_-]{11}$/.test(v.id)&&v.public===true);
      if(!entries.length)fallback(target,key);
      entries.slice(0,3).forEach(v=>{
        const wrapper=document.createElement('div');wrapper.className='videoCard';
        const title=document.createElement('strong');title.textContent=v.title||'Video PHUCVIA';
        const a=document.createElement('a');a.href='https://www.youtube.com/watch?v='+v.id;a.target='_blank';a.rel='noopener noreferrer';a.textContent='▶ Xem video công khai';a.style.color='#f6c889';
        /* thumb-30-11 */const play=document.createElement('a');play.className='thumb';play.href='https://www.youtube.com/watch?v='+v.id;play.target='_blank';play.rel='noopener noreferrer';play.setAttribute('aria-label','Xem '+(v.title||channelNames[key]));const ti=document.createElement('img');ti.loading='lazy';ti.alt='';ti.src='https://i.ytimg.com/vi/'+v.id+'/hqdefault.jpg';play.append(ti);
        const article=document.createElement('a');
        article.href='bai-viet/'+(curatedArticles[v.id]||'video-'+v.id)+'/';
        article.textContent=curatedArticles[v.id]?'📖 Đọc bài phân tích':'📖 Đọc bài giới thiệu';
        article.style.cssText='display:inline-block;margin:8px 0 0 14px;color:#f6c889;font-weight:700';
        wrapper.append(title,play,a,article);target.appendChild(wrapper);
      });
      const cfg=data.channels&&data.channels[key];
      // A YouTube uploads playlist automatically updates when a verified public Channel ID is supplied.
      if(cfg&&/^UC[A-Za-z0-9_-]{22}$/.test(cfg.channelId||'')){
        const holder=document.getElementById('playlist-'+key);
        const h=document.createElement('h4');h.textContent='Video mới nhất của kênh (tự cập nhật)';h.className='plhead';
        const f=document.createElement('iframe');f.className='embed';f.loading='lazy';f.title='Danh sách video mới '+channelNames[key];f.allow='accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture';f.allowFullscreen=true;f.src='https://www.youtube-nocookie.com/embed/videoseries?list=UU'+cfg.channelId.slice(2);
        holder.append(h,f);const lst=document.getElementById('videos-'+key);if(lst){const hh=document.createElement('h4');hh.className='plhead';hh.textContent='Video nổi bật';lst.before(hh);}
      }
    });
    // Each new public video without an editorial essay gets a short,
    // clearly labeled introductory article, surfaced in the article grid.
    const grid=document.getElementById('articles');
    if(grid){
      const candidates=(data.videos||[]).filter(v=>v.public===true&&!curatedArticles[v.id]&&/^[A-Za-z0-9_-]{11}$/.test(v.id));
      candidates.slice(0,8).reverse().forEach(v=>{
        const card=document.createElement('article');card.className='card';card.dataset.cat=v.channel;
        const cover=document.createElement('a');cover.className='cover';
        cover.href='bai-viet/video-'+v.id+'/';
        const img=document.createElement('img');img.src='https://i.ytimg.com/vi/'+v.id+'/hqdefault.jpg';
        img.alt='Hình thu nhỏ '+v.title;img.loading='lazy';cover.append(img);
        const body=document.createElement('div');body.className='cardbody';
        const meta=document.createElement('div');meta.className='meta';
        meta.textContent=(channelNames[v.channel]||'PHUCVIA')+' · Giới thiệu video';
        const h=document.createElement('h3');const link=document.createElement('a');
        link.href=cover.href;link.textContent=v.title||'Video mới của PHUCVIA MEDIA';h.append(link);
        const p=document.createElement('p');p.textContent=(v.description||'Giới thiệu nội dung của video công khai trên YouTube.').split('\n')[0].slice(0,180);
        const more=document.createElement('a');more.className='more';more.href=cover.href;more.textContent='Đọc bài giới thiệu →';
        body.append(meta,h,p,more);card.append(cover,body);grid.prepend(card);
      });
    }
  }).catch(()=>['khampha','quansu'].forEach(k=>{const e=document.getElementById('videos-'+k);if(e)fallback(e,k);}));
})();
