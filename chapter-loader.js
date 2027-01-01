/* Keep the chapter URL and metadata while loading the shared interactive library. */
(async function(){
 try{const root=new URL('../',location.href);const response=await fetch(root.href);if(!response.ok)throw Error('Library unavailable');const html=await response.text();if(!html.includes('everinward-page-bootstrap'))throw Error('Unexpected library response');document.open();document.write(html);document.close()}catch(_){const status=document.getElementById('chapter-status');if(status)status.textContent='The interactive chapter could not load. Use the link below to open Everinward.';}
})();