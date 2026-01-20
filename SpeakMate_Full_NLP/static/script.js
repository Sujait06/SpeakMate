document.addEventListener('DOMContentLoaded', () => {
  const chat = document.getElementById('chat');
  const msg = document.getElementById('message');
  const send = document.getElementById('send');
  const mode = document.getElementById('mode');
  const nlpInfo = document.getElementById('nlp-info');

  function append(role, text){
    const div = document.createElement('div');
    div.className = role === 'user' ? 'text-right text-blue-700 mb-2' : 'text-left text-gray-800 mb-2';
    div.innerText = (role === 'user' ? 'You: ' : 'Coach: ') + text;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
  }

  send.addEventListener('click', async () => {
    const m = msg.value.trim();
    if(!m) return;
    append('user', m);
    msg.value = '';
    append('coach', '⏳ thinking...');
    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({message: m, mode: mode.value})
      });
      const data = await res.json();
      chat.lastElementChild.remove();
      if(data.reply){
        append('coach', data.reply);
      } else {
        append('coach', data.message || data.error || 'Something went wrong.');
      }
      if(data.nlp){
        nlpInfo.innerText = `Sentiment: ${data.nlp.sentiment} | Emotion: ${data.nlp.emotion} | Keywords: ${data.nlp.keywords.join(', ')}`;
      }
    } catch (e) {
      chat.lastElementChild.remove();
      append('coach', '⚠️ Server error.');
      console.error(e);
    }
  });
  msg.addEventListener('keypress', e => { if(e.key === 'Enter') send.click(); });
});
