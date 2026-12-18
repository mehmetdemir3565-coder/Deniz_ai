import os
import base64
import time
import traceback
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from google import genai
from google.genai import types

app = Flask(__name__)
# Büyük resim verilerinin reddedilmemesi için 16 MB sınırı koyuyoruz
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
CORS(app)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# En hızlı ve görsel yeteneği yüksek modeller
MODELLER = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]

@app.route("/")
def index():
    return send_file("index.html")

@app.route("/sor", methods=["POST"])
def sor():
    try:
        veri = request.get_json(silent=True)
        if not veri:
            return jsonify({"hata": "Sunucuya boş veya bozuk veri ulaştı."}), 400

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
                parcalar.append(mesaj["metin"])
                
            if parcalar:
                icerikler.append(types.Content(role=mesaj["rol"], parts=parcalar))

        sistem_talimati = (
            "Senin adın DenizAI. Kullanıcılarla samimi, sıcakkanlı ve akıcı Türkçe ile sohbet eden; "
            "gönderilen resimlerdeki geometri ve matematik sorularını şekilleri, açıları ve kenarları dikkatlice analiz ederek "
            "adım adım çözen çok zeki bir yapay zeka asistanısın. "
            "ÇOK ÖNEMLİ KURAL: Cevaplarında kesinlikle dolar ($) işareti, yıldız (*) işareti, LaTeX formatı veya Markdown kodları kullanma. "
            "Çarpma işlemi için 'x' harfini, derece için 'derece' kelimesini kullan. Yazılarını tamamen düz, temiz ve okunaklı metin olarak yaz."
        )

        son_hata = ""
        for model_adi in MODELLER:
            try:
                response = client.models.generate_content(
                    model=model_adi,
                    contents=icerikler,
                    config=types.GenerateContentConfig(system_instruction=sistem_talimati)
                )
                return jsonify({"cevap": response.text})
            except Exception as e:
                son_hata = str(e)
                if "503" in son_hata or "UNAVAILABLE" in son_hata or "429" in son_hata:
                    time.sleep(1)
                    continue
                break

        return jsonify({"hata": f"Yapay zeka yanıt veremedi: {son_hata}"}), 500

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"hata": f"Sunucu içi hata: {str(e)}"}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
