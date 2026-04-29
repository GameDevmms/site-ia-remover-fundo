"""
PixelAI Backend - Remove Background com REMBG
Servidor Flask para rodar no Replit (ou localmente)
"""

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from rembg import remove
from PIL import Image
import io
import traceback
import os

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)  # Permite requests do seu app web

# Variável global para armazenar o modelo carregado
model = None

def get_model():
    """Carrega o modelo REMBG na primeira requisição"""
    global model
    if model is None:
        print("📦 Carregando modelo REMBG (primeira execução)...")
        from rembg import new_session
        model = new_session()
    return model

@app.route('/')
def index():
    """Serve a página principal (index.html)"""
    return send_from_directory('.', 'index.html')

@app.route('/health', methods=['GET'])
def health():
    """Verifica se o servidor está online"""
    return jsonify({"status": "online", "service": "rembg-server"}), 200

@app.route('/remove-background', methods=['POST'])
def remove_background():
    """
    Remove o fundo de uma imagem
    """
    try:
        if 'image_file' not in request.files:
            return jsonify({"error": "Nenhuma imagem enviada"}), 400
        
        file = request.files['image_file']
        if file.filename == '':
            return jsonify({"error": "Arquivo vazio"}), 400
        
        img = Image.open(file.stream)
        
        if img.size[0] < 10 or img.size[1] < 10:
            return jsonify({"error": "Imagem muito pequena. Mínimo 10x10px"}), 400
        
        if img.size[0] * img.size[1] > 50000000:
            return jsonify({"error": "Imagem muito grande. Máximo 50MP"}), 400
        
        print(f"🖼️  Processando imagem: {img.size}")
        
        model_session = get_model()
        result = remove(img, session=model_session)
        
        output = io.BytesIO()
        result.save(output, format='PNG')
        output.seek(0)
        
        print(f"✅ Fundo removido com sucesso!")
        
        return send_file(
            output,
            mimetype='image/png',
            as_attachment=True,
            download_name='removed-bg.png'
        )
    
    except Exception as e:
        print(f"❌ Erro: {str(e)}")
        print(traceback.format_exc())
        return jsonify({"error": f"Erro ao processar: {str(e)}"}), 500

@app.route('/upscale', methods=['POST'])
def upscale():
    return jsonify({"error": "Upscale ainda não implementado"}), 501

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 PixelAI Server iniciando na porta {port}...")
    print("🔗 Endpoint: POST /remove-background")
    app.run(host='0.0.0.0', port=port, debug=False)
