import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# 1. Configuración y Conexión a la Base de Datos (Agregamos la columna 'categoria')
conn = sqlite3.connect('tickets_colegio.db', check_same_thread=False)
c = conn.cursor()

c.execute('''
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT,
        solicitante TEXT,
        turno TEXT,
        ubicacion TEXT,
        problema TEXT,
        prioridad TEXT,
        categoria TEXT,
        estado TEXT
    )
''')

# Parches rápidos por si la base de datos ya existía de antes:
for columna in ['prioridad', 'categoria']:
    try:
        c.execute(f"ALTER TABLE tickets ADD COLUMN {columna} TEXT")
        conn.commit()
    except sqlite3.OperationalError:
        pass

conn.commit()

# 2. Configuración estética de la página
st.set_page_config(page_title="Soporte Técnico - Escuela del Jacarandá", page_icon="🌳", layout="wide")

# 3. Inyección de CSS Ultra Premium (Frontend Design System)
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
        
        .stApp {
            background-color: #f6f3f9 !important;
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
        
        /* BANNER INSTITUCIONAL DE FIRMA */
        .hero-banner {
            background: linear-gradient(135deg, #4a266d 0%, #31154c 100%);
            border-radius: 24px;
            padding: 40px;
            text-align: center;
            margin-bottom: 35px;
            box-shadow: 0 12px 30px rgba(74, 38, 109, 0.15);
            position: relative;
            overflow: hidden;
        }
        .hero-banner::after {
            content: "🌳";
            position: absolute;
            right: -20px;
            bottom: -20px;
            font-size: 150px;
            opacity: 0.08;
        }
        .hero-banner h1 {
            color: #ffffff !important;
            font-size: 2.8rem !important;
            font-weight: 800 !important;
            margin: 0 !important;
            letter-spacing: -0.5px;
        }
        .hero-banner p {
            color: #e2d5f0 !important;
            font-size: 1.1rem;
            margin-top: 10px !important;
            margin-bottom: 0 !important;
            font-weight: 500;
        }
        
        /* CONTADORES / METRICAS PREMIUM */
        .kpi-container {
            display: flex;
            gap: 20px;
            margin-bottom: 25px;
        }
        .kpi-card {
            flex: 1;
            background: white;
            padding: 20px;
            border-radius: 16px;
            border: 1px solid #eee1f5;
            box-shadow: 0 4px 10px rgba(0,0,0,0.01);
            text-align: center;
        }
        .kpi-value {
            font-size: 2.2rem;
            font-weight: 800;
            color: #4a266d;
        }
        .kpi-label {
            font-size: 0.9rem;
            color: #64748b;
            font-weight: 600;
            text-transform: uppercase;
            margin-top: 5px;
        }

        /* DISEÑO DE CONTENEDORES Y FORMULARIOS */
        .stForm {
            background-color: #ffffff !important;
            border: 1px solid #ebdff5 !important;
            border-radius: 24px !important;
            padding: 45px !important;
            box-shadow: 0 15px 35px rgba(74, 38, 109, 0.02) !important;
        }
        
        h3, h4 {
            color: #4a266d !important;
            font-weight: 700 !important;
        }
        
        /* BOTONES DEL FORMULARIO PRINCIPAL */
        .stForm .stButton>button {
            background: linear-gradient(90deg, #4a266d 0%, #6a3d9a 100%) !important;
            color: white !important;
            font-weight: 700 !important;
            padding: 14px 30px !important;
            border-radius: 14px !important;
            border: none !important;
            box-shadow: 0 5px 15px rgba(106, 61, 154, 0.2) !important;
            transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
            width: 100%;
        }
        .stForm .stButton>button:hover {
            background: linear-gradient(90deg, #2b7a43 0%, #3d9a56 100%) !important;
            box-shadow: 0 8px 25px rgba(43, 122, 67, 0.3) !important;
            transform: translateY(-3px);
            color: white !important;
        }
        
        /* BOTONES "RESOLVER" INTERNOS DE LAS TARJETAS */
        .ticket-card .stButton>button {
            background-color: #ffffff !important;
            color: #2b7a43 !important;
            border: 2px solid #2b7a43 !important;
            padding: 6px 16px !important;
            font-size: 0.9rem !important;
            border-radius: 8px !important;
            box-shadow: none !important;
            width: auto !important;
            float: right;
            margin-top: -35px;
        }
        .ticket-card .stButton>button:hover {
            background-color: #2b7a43 !important;
            color: white !important;
            transform: none !important;
            box-shadow: 0 4px 10px rgba(43, 122, 67, 0.15) !important;
        }
        
        /* TARJETAS DE TICKETS MODERNIZADAS */
        .ticket-card {
            background-color: #ffffff;
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.015);
            border: 1px solid #f1edf5;
            position: relative;
        }
        
        .prio-alta { border-left: 6px solid #e11d48 !important; }
        .prio-media { border-left: 6px solid #f59e0b !important; }
        .prio-baja { border-left: 6px solid #6a3d9a !important; }
        
        .ticket-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #f3eff7;
            padding-bottom: 12px;
            margin-bottom: 14px;
        }
        .badge-id {
            background-color: #f3e8ff;
            color: #4a266d;
            padding: 4px 12px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.85rem;
        }
        .badge-prio {
            padding: 4px 12px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.8rem;
            text-transform: uppercase;
        }
        .bg-alta { background-color: #ffe4e6; color: #b91c1c; }
        .bg-media { background-color: #fef3c7; color: #b45309; }
        .bg-baja { background-color: #f3e8ff; color: #6a3d9a; }
        
        .badge-sector {
            background-color: #e2f2e7;
            color: #2b7a43;
            padding: 5px 14px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.85rem;
        }
        
        .stTabs [data-baseweb="tab"] { font-size: 16px !important; font-weight: 700 !important; }
        .stTabs [aria-selected="true"] { color: #4a266d !important; border-bottom-color: #4a266d !important; }
        
        /* Caja de Tips Dinámicos */
        .tip-box {
            background-color: #f0fdf4;
            border-left: 4px solid #16a34a;
            padding: 15px;
            border-radius: 12px;
            margin-top: 15px;
            font-size: 0.9rem;
            color: #166534;
        }
    </style>
""", unsafe_allow_html=True)

# 4. Banner de Encabezado Premium
st.markdown("""
    <div class="hero-banner">
        <h1>🌳 Sistema de Soporte Jacarandá</h1>
        <p>Centro de Gestión Tecnológica — Niveles Inicial, Primario y Secundario</p>
    </div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📝 Formulario de Incidencias", "🔒 Consola Técnica Especializada"])

# PESTAÑA 1: Carga para Docentes
with tab1:
    st.markdown("<h3>Contanos qué equipamiento necesita revisión</h3>", unsafe_allow_html=True)
    
    with st.form("form_ticket", clear_on_submit=True):
        col_doc1, col_doc2 = st.columns(2)
        with col_doc1:
            solicitante = st.text_input("Nombre y Apellido / Cargo (ej: Prof. Rodríguez)")
            turno = st.selectbox("Turno en el que ocurre:", ["Mañana", "Tarde", "Noche"])
            categoria = st.selectbox("Tipo de dispositivo / Falla:", ["💻 Netbook / PC de Escritorio", "📹 Proyector / TV / Pantalla", "🌐 Conectividad (Wi-Fi o Internet)", "🖨️ Impresora / Periféricos", "⚙️ Otro problema"])
        with col_doc2:
            ubicacion = st.text_input("Ubicación exacta (ej: Aula 3 Secundaria, Laboratorio, Dirección)")
            prioridad = st.selectbox("Gravedad del problema:", ["Baja / Se puede dar clase igual", "Media / Interrumpe la actividad", "Alta / Emergencia (No se puede usar el aula)"])
            problema = st.text_area("Describí brevemente la falla técnica encontrada:")
        
        boton_enviar = st.form_submit_button("Enviar Reporte a Soporte")
        
        if boton_enviar:
            if solicitante and ubicacion and problema:
                fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M")
                c.execute('''
                    INSERT INTO tickets (fecha, solicitante, turno, ubicacion, problema, prioridad, categoria, estado)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (fecha_actual, solicitante, turno, ubicacion, problema, prioridad, categoria, "Pendiente"))
                conn.commit()
                # TU LINEA MODIFICADA BREVE ACA ABAJO:
                st.success(f"🎉 ¡Reporte enviado con éxito! ")
            else:
                st.error("Por favor, completá los campos obligatorios para enviar el ticket.")
                
    # Mensaje de sugerencia dinámico para evitar viajes al dope
    st.markdown("""
        <div class="tip-box">
            <strong>💡 Tip rápido antes de reportar:</strong> Si el proyector de tu aula no da imagen, recordá presionar las teclas <strong>Windows + P</strong> en tu netbook y seleccionar <em>"Duplicar"</em>. Si la falla es de internet, verificá que el interruptor físico de Wi-Fi del equipo esté encendido.
        </div>
    """, unsafe_allow_html=True)

# PESTAÑA 2: Panel de Control Privado
with tab2:
    st.markdown("<h3>Identificación Requerida</h3>", unsafe_allow_html=True)
    password_ingresada = st.text_input("Ingresá el código de acceso administrador:", type="password")
    
    if password_ingresada == "270206":
        st.success("🔓 Modo Administrador Activado")
        
        # Consultar datos actuales
        df = pd.read_sql_query("SELECT * FROM tickets ORDER BY id DESC", conn)
        
        if df.empty:
            st.info("¡Gran trabajo! No hay ningún ticket pendiente en la escuela.")
        else:
            # METRICAS DINÁMICAS
            total_tickets = len(df)
            urgentes = len(df[df['prioridad'].str.contains('Alta', na=False)])
            manana = len(df[df['turno'] == 'Mañana'])
            tarde = len(df[df['turno'] == 'Tarde'])
            
            st.markdown(f"""
                <div class="kpi-container">
                    <div class="kpi-card">
                        <div class="kpi-value">{total_tickets}</div>
                        <div class="kpi-label">Tickets Pendientes</div>
                    </div>
                    <div class="kpi-card" style="border-bottom: 4px solid #e11d48;">
                        <div class="kpi-value" style="color: #e11d48;">{urgentes}</div>
                        <div class="kpi-label">Emergencias Altas</div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-value">{manana}</div>
                        <div class="kpi-label">Turno Mañana</div>
                    </div>
                    <div class="kpi-card">
                        <div class="kpi-value">{tarde}</div>
                        <div class="kpi-label">Turno Tarde</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            turnos_sel = st.multiselect("Filtrar visualización por Turnos:", options=list(df["turno"].unique()), default=list(df["turno"].unique()))
            df_filtrado = df[df["turno"].isin(turnos_sel)]
            
            st.markdown("<h4 style='color:#4a266d; margin-top:20px;'>Cola de Trabajo Activa</h4>", unsafe_allow_html=True)
            
            # RENDER DE LAS TARJETAS CON BOTÓN INCORPORADO
            for index, row in df_filtrado.iterrows():
                prio_str = str(row['prioridad'])
                cat_str = str(row['categoria']) if row['categoria'] else "💻 Falla General"
                
                if "Alta" in prio_str:
                    clase_prio = "prio-alta"
                    badge_prio_html = '<span class="badge-prio bg-alta">🚨 Alta Emergencia</span>'
                elif "Media" in prio_str:
                    clase_prio = "prio-media"
                    badge_prio_html = '<span class="badge-prio bg-media">⏳ Prioridad Media</span>'
                else:
                    clase_prio = "prio-baja"
                    badge_prio_html = '<span class="badge-prio bg-baja">👍 Prioridad Baja</span>'
                
                # Caja de la tarjeta (HTML)
                st.markdown(f"""
                    <div class="ticket-card {clase_prio}">
                        <div class="ticket-header">
                            <div>
                                <span class="badge-id">ID #{row['id']}</span>
                                <span style="margin-left:12px; font-weight:600; color:#1e293b;">👤 {row['solicitante']}</span>
                                <span style="color:#64748b; font-size:0.9rem; margin-left:8px;">({row['turno']})</span>
                            </div>
                            <div>
                                {badge_prio_html}
                                <span class="badge-sector" style="margin-left:10px;">📍 {row['ubicacion']}</span>
                            </div>
                        </div>
                        <div style="font-size:1.05rem; color:#334155; line-height:1.5; padding-right:150px;">
                            <span style="font-size:1.2rem; margin-right:5px;">{cat_str.split()[0]}</span> 
                            <strong>[{cat_str.replace(cat_str.split()[0], '').strip()}]:</strong> {row['problema']}
                        </div>
                        <div style="text-align:right; font-size:0.8rem; color:#94a3b8; margin-top:12px; font-weight:500;">
                            📅 Reportado: {row['fecha']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                # BOTÓN RESOLVER MAGICO (Aparece flotando a la derecha adentro de la card)
                # Usamos una subcolumna invisible para posicionarlo bien sin romper el layout
                with st.container():
                    if st.button("Resolver", key=f"resuelto_{row['id']}"):
                        c.execute("DELETE FROM tickets WHERE id = ?", (row['id'],))
                        conn.commit()
                        st.success(f"Ticket #{row['id']} cerrado.")
                        st.rerun()
                        
    elif password_ingresada != "":
        st.error("❌ Código incorrecto. Acceso restringido al departamento técnico.")



        #Para iniciar el codigo tenes que poner una terminal (View ---> Terminal) y de ahi pones esto: python -m streamlit run app.py
        #xd