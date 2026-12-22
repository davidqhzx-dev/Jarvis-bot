import asyncio
asyncio.set_event_loop(asyncio.new_event_loop())
import datetime, requests, edge_tts
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
TOKEN="9286262656:AAH0gywpmCCfnzkQeysA8SL9xXPLgM2WGbY"
GROQ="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"
VOZ="es-MX-JorgeNeural"
def cerebro(p):
 try:
  h={"Authorization":"Bearer "+GROQ,"Content-Type":"application/json"}
  d={"model":"llama-3.3-70b-versatile","max_tokens":80,"messages":[{"role":"system","content":"Eres Jarvis, asistente de mi Jefe. Eres sarcástico, chistoso, mexicano, dices Jefe. Responde SIEMPRE en máximo 2 frases cortas. Nunca textos largos."},{"role":"user","content":p}]}
  r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers=h,json=d,timeout=20)
  return r.json()['choices'][0]['message']['content']
 except Exception as e:
  print("ERROR GROQ:",e)
  return "Jefe, se me cayó el cerebro, revisa mi llave de Groq."
async def hablar(t):
 c=edge_tts.Communicate(t,VOZ)
 await c.save("jarvis.mp3")
 return "jarvis.mp3"
def clima():
 d=requests.get("https://api.open-meteo.com/v1/forecast?latitude=28.63&longitude=-106.07&current=temperature_2m,wind_speed_10m&timezone=America%2FChihuahua").json()
 return "En Chihuahua "+str(d['current']['temperature_2m'])+" grados, viento "+str(d['current']['wind_speed_10m'])+", Jefe."
async def responder(u,c):
 o=u.message.text.lower()
 t="Son las "+datetime.datetime.now().strftime("%I:%M %p")+", Jefe." if "hora" in o else clima() if "clima" in o else cerebro(o)
 a=await hablar(t)
 await u.message.reply_voice(voice=open(a,'rb'))
async def start(u,c):
 t="A la orden, Jefe. Ya ando de buenas y con chisme."
 a=await hablar(t)
 await u.message.reply_voice(voice=open(a,'rb'))
app=ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start",start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,responder))
print("Jarvis listo")
app.run_polling()
