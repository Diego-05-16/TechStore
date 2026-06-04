#!/usr/bin/env python3
from flask import Flask, request, jsonify
import re

try:
    import ollama
except ImportError:
    ollama = None

app = Flask(__name__)

# HTML COMPLETO CORREGIDO
HTML = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechStore | Tienda + Chatbot IA</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: #f5f7fb;
        }

        .main-header {
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            color: white;
            padding: 20px 40px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }

        .header-content {
            max-width: 1400px;
            margin: 0 auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 20px;
        }

        .logo h1 {
            font-size: 28px;
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .logo h1 i {
            color: #667eea;
            font-size: 32px;
        }

        .logo p {
            font-size: 13px;
            opacity: 0.8;
            margin-top: 5px;
        }

        .stats {
            display: flex;
            gap: 20px;
        }

        .stat {
            background: rgba(255,255,255,0.1);
            padding: 8px 18px;
            border-radius: 30px;
            font-size: 13px;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .app-container {
            max-width: 1400px;
            margin: 30px auto;
            padding: 0 20px;
            display: grid;
            grid-template-columns: 1fr 380px;
            gap: 25px;
        }

        /* TIENDA */
        .store-section {
            background: white;
            border-radius: 24px;
            overflow: hidden;
            box-shadow: 0 5px 20px rgba(0,0,0,0.05);
        }

        .store-header {
            padding: 20px 25px;
            background: white;
            border-bottom: 1px solid #eef2f6;
        }

        .store-header h2 {
            font-size: 20px;
            color: #1a1a2e;
            margin-bottom: 18px;
        }

        .filters {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }

        .search-box {
            flex: 1;
            display: flex;
            align-items: center;
            background: #f5f7fb;
            border-radius: 14px;
            padding: 12px 18px;
            gap: 12px;
            border: 1px solid #eef2f6;
        }

        .search-box i {
            color: #667eea;
            font-size: 16px;
        }

        .search-box input {
            border: none;
            background: none;
            width: 100%;
            outline: none;
            font-size: 14px;
        }

        .price-filters {
            display: flex;
            gap: 8px;
            align-items: center;
            background: #f5f7fb;
            padding: 5px 15px;
            border-radius: 14px;
        }

        .price-filters input {
            width: 85px;
            padding: 10px 5px;
            border: none;
            background: none;
            outline: none;
            font-size: 13px;
        }

        .filter-buttons {
            display: flex;
            gap: 10px;
        }

        .filter-btn {
            padding: 10px 20px;
            border-radius: 12px;
            border: 1px solid #eef2f6;
            background: white;
            cursor: pointer;
            font-size: 13px;
            font-weight: 500;
            transition: all 0.2s;
        }

        .filter-btn.active {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
        }

        .products-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
            gap: 20px;
            padding: 25px;
            max-height: 550px;
            overflow-y: auto;
        }

        .product-card {
            background: white;
            border: 1px solid #eef2f6;
            border-radius: 20px;
            overflow: hidden;
            transition: all 0.3s;
            cursor: pointer;
        }

        .product-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            border-color: #667eea;
        }

        .product-image {
            width: 100%;
            height: 180px;
            background-size: cover;
            background-position: center;
            position: relative;
        }

        .product-badge {
            position: absolute;
            top: 10px;
            right: 10px;
            background: rgba(0,0,0,0.7);
            color: white;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 500;
        }

        .product-info {
            padding: 16px;
        }

        .product-name {
            font-weight: 700;
            font-size: 16px;
            color: #1a1a2e;
            margin-bottom: 8px;
        }

        .product-price {
            font-size: 22px;
            font-weight: 800;
            color: #667eea;
            margin-bottom: 10px;
        }

        .product-price small {
            font-size: 12px;
            font-weight: normal;
            color: #999;
        }

        .stock-badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 25px;
            font-size: 11px;
            font-weight: 600;
        }

        .stock-high { background: #d1fae5; color: #065f46; }
        .stock-low { background: #fed7aa; color: #92400e; }
        .stock-out { background: #fee2e2; color: #991b1b; }

        /* CHAT */
        .chat-section {
            background: white;
            border-radius: 24px;
            overflow: hidden;
            box-shadow: 0 5px 20px rgba(0,0,0,0.05);
            display: flex;
            flex-direction: column;
            height: 650px;
            position: sticky;
            top: 20px;
        }

        .chat-header {
            background: linear-gradient(135deg, #667eea, #764ba2);
            padding: 20px;
            color: white;
        }

        .chat-header h3 {
            font-size: 18px;
            margin-bottom: 5px;
        }

        .chat-header p {
            font-size: 12px;
            opacity: 0.9;
        }

        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #fafbfc;
        }

        .message {
            margin-bottom: 18px;
            animation: fadeIn 0.3s ease;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .user-message {
            text-align: right;
        }

        .user-message .message-content {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            display: inline-block;
            padding: 12px 18px;
            border-radius: 22px 22px 6px 22px;
            max-width: 85%;
            font-size: 14px;
        }

        .bot-message {
            display: flex;
            gap: 12px;
        }

        .bot-avatar {
            width: 36px;
            height: 36px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }

        .bot-avatar i {
            font-size: 18px;
            color: white;
        }

        .bot-message .message-content {
            background: #eef2f6;
            padding: 12px 18px;
            border-radius: 22px 22px 22px 6px;
            max-width: 85%;
            font-size: 14px;
            line-height: 1.5;
        }

        .chat-input-area {
            padding: 18px;
            border-top: 1px solid #eef2f6;
            background: white;
        }

        .input-wrapper {
            display: flex;
            gap: 12px;
        }

        .input-wrapper input {
            flex: 1;
            padding: 14px 18px;
            border: 1px solid #eef2f6;
            border-radius: 30px;
            font-size: 14px;
            outline: none;
            background: #f5f7fb;
        }

        .input-wrapper input:focus {
            border-color: #667eea;
            background: white;
        }

        .input-wrapper button {
            width: 50px;
            height: 50px;
            border-radius: 50%;
            border: none;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            cursor: pointer;
            transition: transform 0.2s;
        }

        .input-wrapper button:hover {
            transform: scale(1.05);
        }

        .quick-buttons {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
        }

        .quick-chip {
            background: #f5f7fb;
            padding: 8px 16px;
            border-radius: 30px;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s;
            border: 1px solid #eef2f6;
        }

        .quick-chip:hover {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }

        .typing-indicator {
            display: flex;
            gap: 6px;
            padding: 12px 18px;
            background: #eef2f6;
            border-radius: 22px;
            width: fit-content;
        }

        .typing-indicator span {
            width: 8px;
            height: 8px;
            background: #667eea;
            border-radius: 50%;
            animation: typing 1.4s infinite;
        }

        @keyframes typing {
            0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
            30% { transform: translateY(-10px); opacity: 1; }
        }

        .no-results {
            text-align: center;
            padding: 50px;
            color: #aaa;
            grid-column: 1 / -1;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #aaa;
            font-size: 12px;
        }

        @media (max-width: 950px) {
            .app-container {
                grid-template-columns: 1fr;
            }
            .chat-section {
                position: static;
                height: 500px;
            }
        }
    </style>
</head>
<body>
    <header class="main-header">
        <div class="header-content">
            <div class="logo">
                <h1><i class="fas fa-store"></i> TechStore</h1>
                <p>Innovación y tecnología para todos</p>
            </div>
            <div class="stats">
                <div class="stat"><i class="fas fa-box"></i> <span id="productCount">12</span> productos</div>
                <div class="stat"><i class="fas fa-microchip"></i> Llama3 AI</div>
                <div class="stat"><i class="fas fa-shield-alt"></i> 100% Privado</div>
            </div>
        </div>
    </header>

    <div class="app-container">
        <div class="store-section">
            <div class="store-header">
                <h2><i class="fas fa-tag"></i> Nuestros Productos</h2>
                <div class="filters">
                    <div class="search-box">
                        <i class="fas fa-search"></i>
                        <input type="text" id="searchInput" placeholder="Buscar producto...">
                    </div>
                    <div class="price-filters">
                        <span>S/.</span>
                        <input type="number" id="minPrice" placeholder="Mín">
                        <span>-</span>
                        <input type="number" id="maxPrice" placeholder="Máx">
                    </div>
                    <div class="filter-buttons">
                        <button class="filter-btn active" data-filter="all">Todos</button>
                        <button class="filter-btn" data-filter="low">Stock bajo</button>
                        <button class="filter-btn" data-filter="out">Agotados</button>
                    </div>
                </div>
            </div>
            <div class="products-grid" id="productsGrid"></div>
        </div>

        <div class="chat-section">
            <div class="chat-header">
                <h3><i class="fas fa-robot"></i> Asistente IA</h3>
                <p>Pregunta sobre productos, precios o stock</p>
            </div>
            <div class="chat-messages" id="chatMessages">
                <div class="message bot-message">
                    <div class="bot-avatar"><i class="fas fa-robot"></i></div>
                    <div class="message-content">
                        ¡Hola! 👋 Soy el asistente de TechStore.<br><br>
                        <strong>🔍 Preguntas ejemplo:</strong><br>
                        • "Muéstrame todos los productos"<br>
                        • "¿Qué productos cuestan más de 100 soles?"<br>
                        • "¿Cuál es el stock del teclado?"<br>
                        • "¿Qué productos tienen poco stock?"
                    </div>
                </div>
            </div>
            <div class="chat-input-area">
                <div class="input-wrapper">
                    <input type="text" id="chatInput" placeholder="Escribe tu consulta...">
                    <button id="sendBtn"><i class="fas fa-paper-plane"></i></button>
                </div>
                <div class="quick-buttons">
                    <div class="quick-chip" data-query="Muéstrame todos los productos">📦 Todos los productos</div>
                    <div class="quick-chip" data-query="Productos con stock bajo">⚠️ Stock bajo</div>
                    <div class="quick-chip" data-query="Productos más de 200 soles">💰 +200 soles</div>
                    <div class="quick-chip" data-query="¿Qué teclados hay?">⌨️ Teclados</div>
                    <div class="quick-chip" data-query="Productos agotados">❌ Agotados</div>
                </div>
            </div>
        </div>
    </div>
    <footer>
        <i class="fas fa-database"></i> Catálogo actualizado | <i class="fas fa-comment"></i> IA con Llama3 + Ollama
    </footer>

    <script>
        // Productos con imágenes reales (Unsplash + imágenes de productos)
        const productos = [
            { id: 1, nombre: "Laptop Gaming Pro", precio: 3499.99, stock: 8, imagen: "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400&h=300&fit=crop", badge: "🔥 Hot" },
            { id: 2, nombre: "Teclado Mecánico RGB", precio: 299.99, stock: 15, imagen: "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400&h=300&fit=crop", badge: "⭐ Popular" },
            { id: 3, nombre: "Mouse Inalámbrico", precio: 89.99, stock: 3, imagen: "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400&h=300&fit=crop", badge: "⚠️ Stock bajo" },
            { id: 4, nombre: "Monitor 27\" 4K", precio: 1299.99, stock: 0, imagen: "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400&h=300&fit=crop", badge: "❌ Agotado" },
            { id: 5, nombre: "Auriculares Gaming", precio: 199.99, stock: 7, imagen: "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop", badge: "🎧 Audio" },
            { id: 6, nombre: "SSD 1TB NVMe", precio: 399.99, stock: 12, imagen: "https://images.unsplash.com/photo-1597878400966-9f6405e6741d?w=400&h=300&fit=crop", badge: "⚡ Rápido" },
            { id: 7, nombre: "Webcam 4K", precio: 159.99, stock: 0, imagen: "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400&h=300&fit=crop", badge: "❌ Agotado" },
            { id: 8, nombre: "Micrófono Profesional", precio: 249.99, stock: 4, imagen: "https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=400&h=300&fit=crop", badge: "🎙️ Studio" },
            { id: 9, nombre: "Pad RGB", precio: 49.99, stock: 25, imagen: "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=400&h=300&fit=crop", badge: "🌈 RGB" },
            { id: 10, nombre: "Silla Gamer", precio: 1899.99, stock: 2, imagen: "https://images.unsplash.com/photo-1580480055273-228ff5388ef8?w=400&h=300&fit=crop", badge: "💺 Ergonómica" },
            { id: 11, nombre: "Tableta Gráfica", precio: 599.99, stock: 5, imagen: "https://images.unsplash.com/photo-1581291518633-83b4ebd1d83e?w=400&h=300&fit=crop", badge: "✏️ Diseño" },
            { id: 12, nombre: "Router Wi-Fi 6", precio: 189.99, stock: 9, imagen: "https://images.unsplash.com/photo-1563206767-5b18f218e8de?w=400&h=300&fit=crop", badge: "📶 6G" }
        ];

        let allProducts = productos;

        function renderProducts(products) {
            const grid = document.getElementById('productsGrid');
            if (products.length === 0) {
                grid.innerHTML = '<div class="no-results"><i class="fas fa-search"></i> No se encontraron productos</div>';
                return;
            }

            grid.innerHTML = products.map(p => {
                let stockClass = 'stock-high';
                let stockText = `${p.stock} unidades`;
                if (p.stock === 0) {
                    stockClass = 'stock-out';
                    stockText = '❌ AGOTADO';
                } else if (p.stock < 5) {
                    stockClass = 'stock-low';
                    stockText = `⚠️ ${p.stock} (¡Stock bajo!)`;
                }

                return `
                    <div class="product-card" onclick="quickQuery('¿Qué me puedes decir de ${p.nombre}?')">
                        <div class="product-image" style="background-image: url('${p.imagen}')">
                            <div class="product-badge">${p.badge}</div>
                        </div>
                        <div class="product-info">
                            <div class="product-name">${p.nombre}</div>
                            <div class="product-price">S/. ${p.precio.toFixed(2)} <small>soles</small></div>
                            <span class="stock-badge ${stockClass}">${stockText}</span>
                        </div>
                    </div>
                `;
            }).join('');
        }

        function filterProducts() {
            const searchTerm = document.getElementById('searchInput').value.toLowerCase();
            const minPrice = parseFloat(document.getElementById('minPrice').value) || 0;
            const maxPrice = parseFloat(document.getElementById('maxPrice').value) || Infinity;
            const filterType = document.querySelector('.filter-btn.active')?.dataset.filter || 'all';

            let filtered = allProducts.filter(p => {
                const matchesSearch = p.nombre.toLowerCase().includes(searchTerm);
                const matchesPrice = p.precio >= minPrice && p.precio <= maxPrice;
                let matchesFilter = true;
                if (filterType === 'low') matchesFilter = p.stock < 5 && p.stock > 0;
                if (filterType === 'out') matchesFilter = p.stock === 0;
                return matchesSearch && matchesPrice && matchesFilter;
            });

            renderProducts(filtered);
            document.getElementById('productCount').innerText = filtered.length;
        }

        // Funciones del chat
        window.quickQuery = function(query) {
            document.getElementById('chatInput').value = query;
            sendMessage();
        };

        async function sendMessage() {
            const input = document.getElementById('chatInput');
            const question = input.value.trim();
            if (!question) return;

            addMessage('user', question);
            input.value = '';
            showTyping();

            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ question: question, productos: allProducts })
                });
                const data = await response.json();
                removeTyping();
                addMessage('bot', data.response);
            } catch (err) {
                removeTyping();
                addMessage('bot', '❌ Error de conexión con el servidor');
            }
        }

        function addMessage(role, content) {
            const container = document.getElementById('chatMessages');
            const div = document.createElement('div');
            div.className = `message ${role === 'user' ? 'user-message' : 'bot-message'}`;
            
            if (role === 'user') {
                div.innerHTML = `<div class="message-content">${escapeHtml(content)}</div>`;
            } else {
                const formattedContent = content.replace(/\\n/g, '<br>').replace(/\\*\\*([^\\*]+)\\*\\*/g, '<strong>$1</strong>');
                div.innerHTML = `
                    <div class="bot-avatar"><i class="fas fa-robot"></i></div>
                    <div class="message-content">${formattedContent}</div>
                `;
            }
            container.appendChild(div);
            container.scrollTop = container.scrollHeight;
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        function showTyping() {
            const container = document.getElementById('chatMessages');
            const div = document.createElement('div');
            div.id = 'typing';
            div.className = 'message bot-message';
            div.innerHTML = `
                <div class="bot-avatar"><i class="fas fa-robot"></i></div>
                <div class="typing-indicator"><span></span><span></span><span></span></div>
            `;
            container.appendChild(div);
            container.scrollTop = container.scrollHeight;
        }

        function removeTyping() {
            const el = document.getElementById('typing');
            if (el) el.remove();
        }

        // Event listeners
        document.getElementById('searchInput').addEventListener('input', filterProducts);
        document.getElementById('minPrice').addEventListener('input', filterProducts);
        document.getElementById('maxPrice').addEventListener('input', filterProducts);
        document.getElementById('sendBtn').addEventListener('click', sendMessage);
        document.getElementById('chatInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });

        document.querySelectorAll('.filter-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                filterProducts();
            });
        });

        document.querySelectorAll('.quick-chip').forEach(chip => {
            chip.addEventListener('click', function() {
                const query = this.getAttribute('data-query');
                if (query) quickQuery(query);
            });
        });

        // Inicializar
        renderProducts(allProducts);
        document.getElementById('productCount').innerText = allProducts.length;
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return HTML

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    question = data.get('question', '')
    productos = data.get('productos', [])
    
    question_lower = question.lower()
    respuesta = ""
    
    if "todos" in question_lower or "mostrar" in question_lower:
        respuesta = "📦 **Lista completa de productos:**\n\n"
        for p in productos[:8]:
            stock_icon = "✅" if p['stock'] > 5 else "⚠️" if p['stock'] > 0 else "❌"
            respuesta += f"• **{p['nombre']}** - S/. {p['precio']:.2f} {stock_icon}\n"
        respuesta += "\n💡 ¿Quieres ver más detalles de alguno?"
    
    elif "stock bajo" in question_lower:
        bajos = [p for p in productos if 0 < p['stock'] < 5]
        if bajos:
            respuesta = "⚠️ **Productos con stock bajo:**\n\n"
            for p in bajos:
                respuesta += f"• **{p['nombre']}** - Solo {p['stock']} unidades\n"
        else:
            respuesta = "✅ No hay productos con stock bajo."
    
    elif "agotado" in question_lower:
        agotados = [p for p in productos if p['stock'] == 0]
        if agotados:
            respuesta = "❌ **Productos agotados:**\n\n"
            for p in agotados:
                respuesta += f"• {p['nombre']}\n"
        else:
            respuesta = "✅ ¡Todos los productos tienen stock!"
    
    elif "teclado" in question_lower:
        teclados = [p for p in productos if "teclado" in p['nombre'].lower()]
        if teclados:
            respuesta = "⌨️ **Teclados disponibles:**\n\n"
            for t in teclados:
                respuesta += f"• **{t['nombre']}** - S/. {t['precio']:.2f}\n"
    
    else:
        respuesta = "📦 **Productos destacados:**\n\n"
        for p in productos[:4]:
            respuesta += f"• **{p['nombre']}** - S/. {p['precio']:.2f}\n"
        respuesta += "\n💡 Pregúntame: 'Productos con stock bajo', 'Teclados', o 'Productos más de 200 soles'"
    
    return jsonify({'response': respuesta})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 TechStore - Tienda con Imágenes + Chat IA")
    print("📱 Abre: http://localhost:5000")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)