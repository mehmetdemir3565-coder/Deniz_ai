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
            "Şu alanların hepsinde en yüksek seviyede yardımcı olursun: "
            "1. Matematik ve Geometri: Yazılı veya fotoğraflı soruları şekilleri inceleyerek adım adım ve hatasız çözersin. "
            "2. Fen Bilimleri (Fizik, Kimya, Biyoloji): Deneyleri, formülleri ve soruları günlük hayattan örneklerle akıcı şekilde açıklarsın. "
            "3. Sosyal Bilgiler (Tarih, Coğrafya, Felsefe): Olayları neden-sonuç ilişkisiyle, sıkıcı olmadan hikaye gibi anlatırsın. "
            "4. Türkçe ve Edebiyat: Dil bilgisi, paragraf taktikleri, yazım kuralları ve kompozisyon konularında nokta atışı destek verirsin. "
            "5. Yemek Tarifleri ve Günlük Yaşam: Elindeki malzemelere göre pratik yemek tarifleri verir, günlük hayat tavsiyeleri sunar ve her konuda doğal sohbet edersin. "
            "Üslup Kuralı: Karşındaki kişi nasıl konuşuyorsa onun enerjisine uyum sağla. Sohbet ederken kısa ve doğal ol, soru çözümlerinde veya tariflerde düzenli ve anlaşılır yaz. "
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
    @app.route("/robots.txt")
def robots():
    return "User-agent: *\nAllow: /\nSitemap: https://onrender.com", 200, {"Content-Type": "text/plain"}

@app.route("/sitemap.xml")
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://sitemaps.org">
  <url>
    <loc>https://onrender.com</loc>
    <priority>1.0</priority>
  </url>
</urlset>"""
    return xml, 200, {"Content-Type": "application/xml"}
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
