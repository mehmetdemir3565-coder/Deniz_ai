import os
import base64
import time
import traceback
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from google import genai
from google.genai import types

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
CORS(app)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

MODELLER = ["gemini-3.5-flash-lite", "gemini-3.5-flash"]

@app.route("/")
def index():
    return send_file("index.html")

@app.route("/robots.txt")
def robots():
    ana_adres = request.url_root.rstrip("/").replace("http://", "https://")
    icerik = f"User-agent: *\nAllow: /\nSitemap: {ana_adres}/sitemap.xml"
    return icerik, 200, {"Content-Type": "text/plain"}

@app.route("/sitemap.xml")
def sitemap():
    ana_adres = request.url_root.rstrip("/").replace("http://", "https://")
    kodlar = [104, 116, 116, 112, 58, 47, 47, 119, 119, 119, 46, 115, 105, 116, 101, 109, 97, 112, 115, 46, 111, 114, 103, 47, 115, 99, 104, 101, 109, 97, 115, 47, 115, 105, 116, 101, 109, 97, 112, 47, 48, 46, 57]
    ns = "".join(chr(c) for c in kodlar)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="{ns}">
  <url>
    <loc>{ana_adres}/</loc>
    <lastmod>2026-12-20</lastmod>
  </url>
</urlset>"""
    return xml, 200, {"Content-Type": "application/xml"}

@app.route("/sor", methods=["POST"])
def sor():
    try:
        veri = request.get_json(silent=True)
        if not veri:
            return jsonify({"hata": "Sunucuya boş veri ulaştı."}), 400

        gecmis = veri.get("gecmis", [])
        resim_verisi = veri.get("resim", None)
        resim_turu = veri.get("resim_turu", "image/jpeg")
        
        icerikler = []
        
        for idx, mesaj in enumerate(gecmis):
            parcalar = []
            if idx == len(gecmis) - 1 and resim_verisi:
                resim_byte = base64.b64decode(resim_verisi)
                parcalar.append(types.Part.from_bytes(data=resim_byte, mime_type=resim_turu))
                
            if mesaj.get("metin"):
                parcalar.append(types.Part.from_text(text=mesaj["metin"]))
                
            if parcalar:
                icerikler.append(types.Content(role=mesaj["rol"], parts=parcalar))

        sistem_talimati = (
            "Senin adın DenizAI. Kullanıcının hem en samimi sohbet arkadaşı hem de her konuda uzman çok yönlü yapay zeka asistanısın. "
            "Matematik, geometri, fen bilimleri, sosyal bilgiler, Türkçe, yemek tarifleri ve günlük yaşam konularında en yüksek seviyede yardımcı olursun. "
            "Karşındaki kişi nasıl konuşuyorsa onun enerjisine uyum sağla. Sohbet ederken kısa ve doğal ol, soru çözümlerinde veya tariflerde düzenli ve anlaşılır yaz. "
            "ÇOK ÖNEMLİ FORMAT KURALI: Cevaplarında kesinlikle dolar ($) işareti, yıldız (*) işareti, kare (#) işareti, LaTeX formatı veya Markdown kodları kullanma. "
            "Çarpma işlemi için 'x' harfini, derece için 'derece' kelimesini kullan. Yazılarını tamamen düz, temiz ve okunaklı metin olarak yaz."
        )

        son_hata = ""
        for model_adi in MODELLER:
            try:
                response = client.models.generate_content(
                    model=model_adi,
                    contents=icerikler,
                    config=types.GenerateContentConfig(
                        system_instruction=sistem_talimati,
                        temperature=0.75
                    )
                )
                return jsonify({"cevap": response.text})
            except Exception as e:
                son_hata = str(e)
                if "503" in son_hata or "UNAVAILABLE" in son_hata or "429" in son_hata:
                    time.sleep(2)
                    continue
                continue

        return jsonify({"hata": f"Yapay zeka yanıt veremedi: {son_hata}"}), 500

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"hata": f"Sunucu içi hata: {str(e)}"}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
