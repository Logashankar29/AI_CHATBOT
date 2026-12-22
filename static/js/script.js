const form=document.getElementById("chatForm"),input=document.getElementById("messageInput"),messages=document.getElementById("messages"),welcome=document.getElementById("welcome"),sendBtn=document.getElementById("sendBtn");
function showChat(){welcome.style.display="none";messages.style.display="flex"}
function addMessage(role,text,source=""){showChat();const row=document.createElement("div");row.className="message "+role;const avatar=document.createElement("div");avatar.className="avatar";avatar.textContent=role==="user"?"You":"✦";const content=document.createElement("div"),bubble=document.createElement("div");bubble.className="bubble";bubble.textContent=text;content.appendChild(bubble);if(source){const label=document.createElement("div");label.className="source";label.textContent="Source: "+source;content.appendChild(label)}row.append(avatar,content);messages.appendChild(row);row.scrollIntoView({behavior:"smooth",block:"nearest"})}
async function sendMessage(text){const q=text.trim();if(!q)return;addMessage("user",q);input.value="";input.style.height="auto";sendBtn.disabled=true;const typing=document.createElement("div");typing.className="typing";typing.textContent="CampusAI is searching the knowledge base…";messages.appendChild(typing);try{const r=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:q})});const d=await r.json();typing.remove();if(!r.ok)throw new Error(d.error||"Request failed");addMessage("assistant",d.answer,d.source)}catch(e){typing.remove();addMessage("assistant","Sorry, I couldn't process that request. "+e.message)}finally{sendBtn.disabled=false;input.focus()}}
form.addEventListener("submit",e=>{e.preventDefault();sendMessage(input.value)});input.addEventListener("input",()=>{input.style.height="auto";input.style.height=Math.min(input.scrollHeight,120)+"px"});
document.querySelectorAll("[data-question]").forEach(b=>b.addEventListener("click",()=>sendMessage(b.dataset.question)));
async function resetChat(){await fetch("/api/clear",{method:"POST"});messages.innerHTML="";messages.style.display="none";welcome.style.display="block"}
document.getElementById("newChatBtn").addEventListener("click",resetChat);document.getElementById("clearBtn").addEventListener("click",resetChat);

// Restore recent conversation after refreshing the page.
async function loadHistory(){
  try{
    const response=await fetch("/api/history");
    if(!response.ok)return;
    const items=await response.json();
    if(items.length){
      welcome.style.display="none";
      messages.style.display="flex";
      items.forEach(item=>addMessage(item.role,item.content));
    }
  }catch(error){
    console.warn("Chat history could not be loaded:",error);
  }
}
loadHistory();
