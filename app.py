#!/usr/bin/env python3
"""
TechStore — Flask + Ollama (Llama3) + Imágenes
Ejecutar: python app.py
Abrir:    http://localhost:5000
"""

from flask import Flask, jsonify, request, send_from_directory
import os
import google.generativeai as genai

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
if not GEMINI_API_KEY:
    print("WARNING: GEMINI_API_KEY no está configurada. El chat no funcionará sin ella.")
genai.configure(api_key=GEMINI_API_KEY)

GEMINI_MODEL = "gemini-1.5-flash"

app = Flask(__name__, static_folder=".")

# ─────────────────────────────────────────────
#  CATÁLOGO DE PRODUCTOS (con imágenes reales)
# ─────────────────────────────────────────────
PRODUCTOS = [
    {"id": 1,  "nombre": "Laptop Gaming Pro",      "precio": 3499.99, "stock": 8,  "imagen": "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400&h=300&fit=crop", "badge": "🔥 Hot",       "cat": "laptop"},
    {"id": 2,  "nombre": "Teclado Mecánico RGB",   "precio": 299.99,  "stock": 15, "imagen": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400&h=300&fit=crop", "badge": "⭐ Popular",   "cat": "periferico"},
    {"id": 3,  "nombre": "Mouse Inalámbrico",      "precio": 89.99,   "stock": 3,  "imagen": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400&h=300&fit=crop", "badge": "⚠️ Stock bajo", "cat": "periferico"},
    {"id": 4,  "nombre": 'Monitor 27" 4K',         "precio": 1299.99, "stock": 0,  "imagen": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400&h=300&fit=crop", "badge": "❌ Agotado",   "cat": "periferico"},
    {"id": 5,  "nombre": "Auriculares Gaming",     "precio": 199.99,  "stock": 7,  "imagen": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop", "badge": "🎧 Audio",     "cat": "audio"},
    {"id": 6,  "nombre": "SSD 1TB NVMe",           "precio": 399.99,  "stock": 12, "imagen": "https://images.unsplash.com/photo-1597878400966-9f6405e6741d?w=400&h=300&fit=crop", "badge": "⚡ Rápido",    "cat": "accesorio"},
    {"id": 7,  "nombre": "Webcam 4K",              "precio": 159.99,  "stock": 0,  "imagen": "https://images.unsplash.com/photo-1609921212029-bb5a28e60960?w=400&h=300&fit=crop", "badge": "❌ Agotado",   "cat": "periferico"},
    {"id": 8,  "nombre": "Micrófono Profesional",  "precio": 249.99,  "stock": 4,  "imagen": "https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=400&h=300&fit=crop", "badge": "🎙️ Studio",   "cat": "audio"},
    {"id": 9,  "nombre": "Pad RGB XL",             "precio": 49.99,   "stock": 25, "imagen": "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=400&h=300&fit=crop", "badge": "🌈 RGB",       "cat": "accesorio"},
    {"id": 10, "nombre": "Silla Gamer Ergonómica", "precio": 1899.99, "stock": 2,  "imagen": "https://images.unsplash.com/photo-1580480055273-228ff5388ef8?w=400&h=300&fit=crop", "badge": "💺 Ergonómica", "cat": "accesorio"},
    {"id": 11, "nombre": "Tableta Gráfica",        "precio": 599.99,  "stock": 5,  "imagen": "https://images.unsplash.com/photo-1581291518633-83b4ebd1d83e?w=400&h=300&fit=crop", "badge": "✏️ Diseño",    "cat": "accesorio"},
    {"id": 12, "nombre": "Router Wi-Fi 6",         "precio": 189.99,  "stock": 9,  "imagen": "https://images.unsplash.com/photo-1563206767-5b18f218e8de?w=400&h=300&fit=crop", "badge": "📶 Wi-Fi 6",   "cat": "accesorio"},
]

AI_PROVIDER = "gemini"


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/products")
def get_products():
    return jsonify(PRODUCTOS)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    productos = data.get("productos") or PRODUCTOS

    if not question:
        return jsonify({"response": "Por favor escribe una pregunta sobre nuestros productos."})

    context = "INVENTARIO TECHSTORE:\n"
    for p in productos:
        if p["stock"] == 0:
            estado = "AGOTADO"
        elif p["stock"] < 5:
            estado = f"Stock bajo ({p['stock']} unidades)"
        else:
            estado = f"Disponible ({p['stock']} unidades)"
        context += f"  - {p['nombre']}: S/. {p['precio']:.2f} | {estado}\n"

    system_prompt = f"""Eres el asistente oficial de TechStore, una tienda de tecnología en Perú.
Responde siempre en español. Sé amable, directo y usa emojis con moderación.
Usa ÚNICAMENTE el inventario de abajo para responder. No inventes precios ni stock.
Usa formato: listas con • y negritas con **texto**.

{context}

Si preguntan algo que no está en el catálogo, sugiere el producto más parecido.
Termina siempre preguntando si necesitan ayuda con algo más."""

    try:
        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            system_instruction=system_prompt,
            generation_config=genai.types.GenerationConfig(temperature=0.2),
        )
        response = model.generate_content(question)
        answer = response.text.strip()
    except Exception as e:
        print(f"Error en Gemini: {e}")
        answer = fallback_response(question, productos)

    return jsonify({"response": answer})


def fallback_response(question: str, productos: list) -> str:
    """Respuestas automáticas cuando Ollama no está disponible."""
    q = question.lower()

    if any(w in q for w in ["todos", "mostrar", "lista", "catálogo", "catalogo"]):
        lines = "\n".join(f"• **{p['nombre']}** — S/. {p['precio']:.2f}" for p in productos[:8])
        return f"📦 **Catálogo (primeros 8 productos):**\n\n{lines}\n\n¿Quieres saber más de alguno?"

    if "stock bajo" in q or "poco stock" in q or "poco" in q:
        bajos = [p for p in productos if 0 < p["stock"] < 5]
        if bajos:
            lines = "\n".join(f"• **{p['nombre']}** — {p['stock']} uds." for p in bajos)
            return f"⚠️ **Productos con stock bajo:**\n\n{lines}\n\n¡Apresúrate antes de que se agoten!"
        return "✅ No hay productos con stock bajo en este momento."

    if "agotado" in q:
        agotados = [p for p in productos if p["stock"] == 0]
        if agotados:
            lines = "\n".join(f"• {p['nombre']}" for p in agotados)
            return f"❌ **Productos agotados:**\n\n{lines}\n\n💡 Consulta próximamente, reponemos stock regularmente."
        return "✅ ¡Todos los productos tienen stock disponible!"

    if "teclado" in q:
        items = [p for p in productos if "teclado" in p["nombre"].lower()]
        if items:
            lines = "\n".join(f"• **{p['nombre']}** — S/. {p['precio']:.2f} ({p['stock']} uds.)" for p in items)
            return f"⌨️ **Teclados disponibles:**\n\n{lines}"

    if "mouse" in q or "ratón" in q or "raton" in q:
        items = [p for p in productos if "mouse" in p["nombre"].lower()]
        if items:
            lines = "\n".join(f"• **{p['nombre']}** — S/. {p['precio']:.2f} ({p['stock']} uds.)" for p in items)
            return f"🖱️ **Mouse disponibles:**\n\n{lines}"

    if "laptop" in q or "portátil" in q or "portatil" in q:
        items = [p for p in productos if "laptop" in p["nombre"].lower()]
        if items:
            lines = "\n".join(f"• **{p['nombre']}** — S/. {p['precio']:.2f} ({p['stock']} uds.)" for p in items)
            return f"💻 **Laptops disponibles:**\n\n{lines}"

    if any(w in q for w in ["barato", "económico", "economico", "menos de", "precio bajo"]):
        baratos = sorted(productos, key=lambda x: x["precio"])[:4]
        lines = "\n".join(f"• **{p['nombre']}** — S/. {p['precio']:.2f}" for p in baratos)
        return f"💰 **Productos más económicos:**\n\n{lines}"

    if any(w in q for w in ["caro", "premium", "mejor", "más caro"]):
        caros = sorted(productos, key=lambda x: x["precio"], reverse=True)[:4]
        lines = "\n".join(f"• **{p['nombre']}** — S/. {p['precio']:.2f}" for p in caros)
        return f"💎 **Productos premium:**\n\n{lines}"

    for p in productos:
        if any(word in q for word in p["nombre"].lower().split()):
            estado = "❌ Agotado" if p["stock"] == 0 else f"✅ {p['stock']} unidades disponibles"
            return (
                f"🔍 **{p['nombre']}**\n\n"
                f"💰 Precio: S/. {p['precio']:.2f}\n"
                f"📦 Stock: {estado}\n\n"
                f"¿Te interesa? ¿Necesitas más información?"
            )

    return (
        "👋 Puedo ayudarte a buscar productos, consultar precios o verificar stock.\n\n"
        "Prueba preguntando:\n"
        '• "¿Qué laptops tienen?"\n'
        '• "Productos con stock bajo"\n'
        '• "¿Cuánto cuesta el teclado?"'
    )


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("TechStore - Servidor iniciado")
    print("Abre tu navegador en: http://localhost:5000")
    print(f"IA configurada: {AI_PROVIDER.upper()} (Gemini API activa)")
    print("=" * 55 + "\n")
    app.run(debug=True, port=5000)
