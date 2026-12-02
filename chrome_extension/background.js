chrome.runtime.onInstalled.addListener(()=>{
  chrome.contextMenus.create({id:'local-group-send',title:'Gửi vùng đã chọn đến Local Group AI',contexts:['selection']});
});
chrome.contextMenus.onClicked.addListener((info)=>{
  if(info.menuItemId!=='local-group-send'||!info.selectionText)return;
  const text=info.selectionText;
  if(text.length>50000){chrome.tabs.create({url:'http://127.0.0.1:8765/#selection-too-long'});return;}
  chrome.tabs.create({url:'http://127.0.0.1:8765/#import='+encodeURIComponent(text)});
});
