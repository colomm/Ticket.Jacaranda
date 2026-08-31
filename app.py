import streamlit as st
import pandas as pd
from datetime import datetime
from supabase import create_client, Client

# Conexión
url: str = st.secrets["SUPABASE_URL"]
key: str = st.secrets["SUPABASE_KEY"]
supabase: Client = create_client(url, key)

# Guardar ticket nuevo
# (Dentro del bloque 'if boton_enviar:')
data = {
    "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "solicitante": solicitante,
    "nivel": nivel,
    "turno": turno,
    "ubicacion": ubicacion,
    "problema": problema,
    "prioridad": prioridad,
    "categoria": categoria,
    "estado": "Pendiente"
}
supabase.table("tickets").insert(data).execute()

# Cargar tickets (En la pestaña de Admin)
response = supabase.table("tickets").select("*").order("id", desc=True).execute()
df = pd.DataFrame(response.data)

# Resolver/Borrar ticket
# (Dentro del botón '✔ Resolver')
supabase.table("tickets").delete().eq("id", row['id']).execute()
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 1. Configuración y Conexión a la Base de Datos
conn = sqlite3.connect('tickets_colegio.db', check_same_thread=False)
c = conn.cursor()

c.execute('''
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT,
        solicitante TEXT,
        nivel TEXT,
        turno TEXT,
        ubicacion TEXT,
        problema TEXT,
        prioridad TEXT,
        categoria TEXT,
        estado TEXT DEFAULT 'Pendiente',
        fecha_resolucion TEXT
    )
''')

columnas_nuevas = [
    ('prioridad', 'TEXT'),
    ('categoria', 'TEXT'),
    ('nivel', 'TEXT'),
    ('fecha_resolucion', 'TEXT')
]

for col_nombre, col_tipo in columnas_nuevas:
    try:
        c.execute(f"ALTER TABLE tickets ADD COLUMN {col_nombre} {col_tipo}")
        conn.commit()
    except sqlite3.OperationalError:
        pass

conn.commit()

# Función para enviar notificaciones al Administrador de Soporte
def enviar_email_notificacion(ticket_id, solicitante, ubicacion, prioridad, problema):
    try:
        if "email" not in st.secrets:
            return
            
        smtp_server = st.secrets["email"]["smtp_server"]
        smtp_port = int(st.secrets["email"]["smtp_port"])
        sender_email = st.secrets["email"]["sender_email"]
        sender_password = st.secrets["email"]["sender_password"]
        admin_email = st.secrets["email"]["admin_email"]

        msg_admin = MIMEMultipart()
        msg_admin['From'] = sender_email
        msg_admin['To'] = admin_email
        msg_admin['Subject'] = f"🚨 [{prioridad.split('/')[0].strip()}] Nuevo Ticket #{ticket_id} - {ubicacion}"

        cuerpo_admin = f"""
        Se ha registrado un nuevo ticket de soporte en la Escuela del Jacarandá:

        • ID Ticket: #{ticket_id}
        • Solicitante: {solicitante}
        • Ubicación: {ubicacion}
        • Gravedad: {prioridad}
        • Detalle: {problema}

        Accedé a la Consola Técnica para gestionarlo.
        """
        msg_admin.attach(MIMEText(cuerpo_admin, 'plain'))

        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, admin_email, msg_admin.as_string())
        server.quit()
    except Exception as e:
        pass

# 2. Configuración estética
st.set_page_config(page_title="Soporte Técnico - Escuela del Jacarandá", page_icon="🌳", layout="wide")

st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
        
        :root { color-scheme: light !important; }

        .stApp {
            background-color: #f6f3f9 !important;
            color: #1e293b !important;
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        .block-container {
            max-width: 1100px !important;
            padding-top: 3.5rem !important;
            padding-bottom: 3rem !important;
        }

        p, span, label, div, h1, h2, h3, h4, h5, h6 { color: inherit; }

        .stTextInput div[data-baseweb="input"] {
            background-color: #ffffff !important;
            border: 2px solid #cbd5e1 !important;
            border-radius: 12px !important;
            box-shadow: 0 2px 5px rgba(0,0,0,0.03) !important;
        }
        
        .stTextInput div[data-baseweb="input"]:focus-within {
            border-color: #6a3d9a !important;
            box-shadow: 0 0 0 3px rgba(106, 61, 154, 0.15) !important;
        }

        .status-badge {
            display: inline-block;
            background-color: #f0fdf4;
            color: #166534;
            border: 1px solid #bbf7d0;
            padding: 5px 14px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-top: 10px;
        }

        .stForm {
            background-color: #ffffff !important;
            border: 1px solid #ebdff5 !important;
            border-radius: 20px !important;
            padding: 30px !important;
            box-shadow: 0 10px 30px rgba(74, 38, 109, 0.02) !important;
        }
        
        h3, h4 { color: #4a266d !important; font-weight: 700 !important; }
        
        .info-card {
            background-color: #ffffff;
            border: 1px solid #ebdff5;
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 15px;
        }
        
        .info-card h4 { font-size: 1rem; margin-bottom: 8px; }
        .info-card p { font-size: 0.85rem; color: #64748b; margin: 0; line-height: 1.4; }

        .stForm .stButton>button {
            background: linear-gradient(90deg, #4a266d 0%, #6a3d9a 100%) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            padding: 12px 25px !important;
            border-radius: 12px !important;
            border: none !important;
            box-shadow: 0 5px 15px rgba(106, 61, 154, 0.2) !important;
            transition: all 0.3s ease !important;
            width: 100%;
        }
        .stForm .stButton>button:hover {
            background: linear-gradient(90deg, #2b7a43 0%, #3d9a56 100%) !important;
            transform: translateY(-2px);
            color: #ffffff !important;
        }

        .kpi-container { display: flex; gap: 15px; margin-bottom: 25px; }
        .kpi-card {
            flex: 1;
            background: #ffffff !important;
            padding: 18px;
            border-radius: 14px;
            border: 1px solid #eee1f5;
            text-align: center;
        }
        .kpi-value { font-size: 2rem; font-weight: 800; color: #4a266d !important; }
        .kpi-label { font-size: 0.8rem; color: #64748b !important; font-weight: 600; text-transform: uppercase; }

        div.stButton > button[key^="resuelto_"] {
            background-color: #ffffff !important;
            color: #2b7a43 !important;
            border: 2px solid #2b7a43 !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
            width: 100% !important;
        }
        div.stButton > button[key^="resuelto_"]:hover {
            background-color: #2b7a43 !important;
            color: #ffffff !important;
        }

        .ticket-card {
            background-color: #ffffff !important;
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 15px;
            border: 1px solid #f1edf5;
        }
        
        .prio-alta { border-left: 6px solid #e11d48 !important; }
        .prio-media { border-left: 6px solid #f59e0b !important; }
        .prio-baja { border-left: 6px solid #6a3d9a !important; }
        .prio-resuelto { border-left: 6px solid #2b7a43 !important; }
        
        .ticket-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #f3eff7;
            padding-bottom: 10px;
            margin-bottom: 12px;
        }
        .badge-id {
            background-color: #f3e8ff !important;
            color: #4a266d !important;
            padding: 4px 10px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.8rem;
        }
        .badge-prio {
            padding: 4px 10px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.75rem;
            text-transform: uppercase;
        }
        .bg-alta { background-color: #ffe4e6 !important; color: #b91c1c !important; }
        .bg-media { background-color: #fef3c7 !important; color: #b45309 !important; }
        .bg-baja { background-color: #f3e8ff !important; color: #6a3d9a !important; }
        .bg-resuelto { background-color: #dcfce7 !important; color: #15803d !important; }
        
        .badge-sector {
            background-color: #e2f2e7 !important;
            color: #2b7a43 !important;
            padding: 4px 10px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.8rem;
        }

        .stTabs [data-baseweb="tab"] { font-size: 15px !important; font-weight: 700 !important; }
        .stTabs [aria-selected="true"] { color: #4a266d !important; border-bottom-color: #4a266d !important; }
    </style>
""", unsafe_allow_html=True)

# 3. Encabezado Centrado
col_a, col_b, col_c = st.columns([0.2, 3.6, 0.2])
with col_b:
    imagen_encontrada = False
    for archivo in ["logo.jpg", "logo.JPG", "logo.png", "logo.PNG", "LOGO_JACA_16_9.jpg"]:
        try:
            st.image(archivo, use_container_width=True)
            imagen_encontrada = True
            break
        except Exception:
            continue
            
    if not imagen_encontrada:
        st.title("🌳 Escuela del Jacarandá")

st.markdown("""
    <div style="text-align: center; margin-bottom: 25px;">
        <span class="status-badge">🟢 Mesa de Ayuda Activa</span>
        <span class="status-badge" style="background-color: #f1f5f9; color: #475569; border-color: #e2e8f0; margin-left: 8px;">⏰ Atención: 09:00 a 12:00 hs</span>
    </div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📝 Formulario de Incidencias", "🔒 Consola Técnica Especializada"])

# PESTAÑA 1: Formulario
with tab1:
    col_main, col_side = st.columns([2.8, 1.2])
    
    with col_main:
        st.markdown("<h3 style='margin-bottom:15px;'>Cargar Nuevo Reporte Técnico</h3>", unsafe_allow_html=True)
        
        with st.form("form_ticket", clear_on_submit=True):
            col_doc1, col_doc2 = st.columns(2)
            with col_doc1:
                solicitante = st.text_input("Nombre y Apellido / Cargo:", placeholder="Ej: Prof. Rodríguez")
                nivel = st.selectbox("Nivel Educativo / Área:", [
                    "Nivel Inicial", 
                    "Nivel Primario", 
                    "Nivel Secundario", 
                    "Administración", 
                    "Dirección"
                ])
                turno = st.selectbox("Turno:", ["Mañana", "Tarde", "Noche"])
            with col_doc2:
                categoria = st.selectbox("Tipo de dispositivo / Falla:", [
                    "💻 Netbook / PC de Escritorio", 
                    "📹 Proyector / TV / Pantalla", 
                    "🌐 Conectividad (Wi-Fi o Internet)", 
                    "🖨️ Impresora / Periféricos", 
                    "⚙️ Otro problema"
                ])
                ubicacion = st.text_input("Ubicación exacta:", placeholder="Ej: Aula 3 Secundaria, Laboratorio")
                prioridad = st.selectbox("Gravedad del problema:", [
                    "Baja / Se puede dar clase igual", 
                    "Media / Interrumpe la actividad", 
                    "Alta / Emergencia (No se puede usar el aula)"
                ])
            
            problema = st.text_area("Descripción breve de la falla:", placeholder="Detallá qué sucede para que podamos ir preparados...")
            boton_enviar = st.form_submit_button("🚀 Enviar Ticket a Soporte")
            
            if boton_enviar:
                if solicitante and ubicacion and problema:
                    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M")
                    c.execute('''
                        INSERT INTO tickets (fecha, solicitante, nivel, turno, ubicacion, problema, prioridad, categoria, estado)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (fecha_actual, solicitante, nivel, turno, ubicacion, problema, prioridad, categoria, "Pendiente"))
                    conn.commit()
                    
                    nuevo_id = c.lastrowid
                    enviar_email_notificacion(nuevo_id, solicitante, ubicacion, prioridad, problema)
                    
                    st.success("🎉 ¡Reporte registrado correctamente! El equipo técnico lo revisará a la brevedad.")
                else:
                    st.error("Por favor, completá los campos obligatorios antes de enviar.")

    with col_side:
        st.markdown("<h4 style='margin-bottom:15px; color:#4a266d;'>📌 Guía Rápida</h4>", unsafe_allow_html=True)
        st.markdown("""
            <div class="info-card">
                <h4>🖥️ Proyectores / TV</h4>
                <p>Presioná <strong>Win + P</strong> en la laptop y elegí <em>"Duplicar"</em> si la pantalla no da imagen.</p>
            </div>
            <div class="info-card">
                <h4>🌐 Sin Internet</h4>
                <p>Verificá que el interruptor físico de Wi-Fi de la notebook esté encendido o que el cable de red esté firme.</p>
            </div>
            <div class="info-card">
                <h4>⏱️ Tiempos de Respuesta</h4>
                <p>Los tickets de <strong>Alta Emergencia</strong> se atienden de manera prioritaria durante el desarrollo de las clases.</p>
            </div>
        """, unsafe_allow_html=True)

# PESTAÑA 2: Panel Admin e Historial
with tab2:
    st.markdown("<h3>Identificación Requerida</h3>", unsafe_allow_html=True)
    password_ingresada = st.text_input("Ingresá el código de acceso administrador:", type="password", placeholder="Ingresá la contraseña aquí...")
    
    if password_ingresada == "270206":
        st.success("🔓 Modo Administrador Activado")
        
        subtab_activos, subtab_historial = st.tabs(["📋 Tickets Activos", "📊 Historial y Métricas"])
        
        with subtab_activos:
            df_pendientes = pd.read_sql_query("SELECT * FROM tickets WHERE estado = 'Pendiente' OR estado IS NULL ORDER BY id DESC", conn)
            
            if df_pendientes.empty:
                st.info("¡Excelente! No hay tickets pendientes registrados.")
            else:
                total_tickets = len(df_pendientes)
                urgentes = len(df_pendientes[df_pendientes['prioridad'].str.contains('Alta', na=False)])
                manana = len(df_pendientes[df_pendientes['turno'] == 'Mañana'])
                tarde = len(df_pendientes[df_pendientes['turno'] == 'Tarde'])
                
                st.markdown(f"""
                    <div class="kpi-container">
                        <div class="kpi-card">
                            <div class="kpi-value">{total_tickets}</div>
                            <div class="kpi-label">Pendientes</div>
                        </div>
                        <div class="kpi-card" style="border-bottom: 4px solid #e11d48;">
                            <div class="kpi-value" style="color: #e11d48;">{urgentes}</div>
                            <div class="kpi-label">Urgentes</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">{manana}</div>
                            <div class="kpi-label">T. Mañana</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">{tarde}</div>
                            <div class="kpi-label">T. Tarde</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                turnos_sel = st.multiselect("Filtrar por Turno:", options=list(df_pendientes["turno"].unique()), default=list(df_pendientes["turno"].unique()))
                df_filtrado = df_pendientes[df_pendientes["turno"].isin(turnos_sel)]
                
                for index, row in df_filtrado.iterrows():
                    prio_str = str(row['prioridad'])
                    cat_str = str(row['categoria']) if row['categoria'] else "💻 Falla General"
                    nivel_str = str(row['nivel']) if row['nivel'] else "Sin Nivel"
                    
                    if "Alta" in prio_str:
                        clase_prio = "prio-alta"
                        badge_prio_html = '<span class="badge-prio bg-alta">🚨 Emergencia</span>'
                    elif "Media" in prio_str:
                        clase_prio = "prio-media"
                        badge_prio_html = '<span class="badge-prio bg-media">⏳ Media</span>'
                    else:
                        clase_prio = "prio-baja"
                        badge_prio_html = '<span class="badge-prio bg-baja">👍 Baja</span>'
                    
                    col_card, col_btn = st.columns([4.8, 1.2])
                    
                    with col_card:
                        st.markdown(f"""
                            <div class="ticket-card {clase_prio}">
                                <div class="ticket-header">
                                    <div>
                                        <span class="badge-id">ID #{row['id']}</span>
                                        <span style="margin-left:10px; font-weight:600; color:#1e293b;">👤 {row['solicitante']}</span>
                                        <span style="color:#64748b; font-size:0.85rem; margin-left:6px;">({nivel_str} - {row['turno']})</span>
                                    </div>
                                    <div>
                                        {badge_prio_html}
                                        <span class="badge-sector" style="margin-left:8px;">📍 {row['ubicacion']}</span>
                                    </div>
                                </div>
                                <div style="font-size:1rem; color:#334155; line-height:1.4;">
                                    <span style="font-size:1.1rem; margin-right:4px;">{cat_str.split()[0]}</span> 
                                    <strong>[{cat_str.replace(cat_str.split()[0], '').strip()}]:</strong> {row['problema']}
                                </div>
                                <div style="text-align:right; font-size:0.75rem; color:#94a3b8; margin-top:10px;">
                                    📅 Reportado: {row['fecha']}
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    with col_btn:
                        st.write("")
                        if st.button("✔ Resolver", key=f"resuelto_{row['id']}"):
                            fecha_res = datetime.now().strftime("%Y-%m-%d %H:%M")
                            c.execute("UPDATE tickets SET estado = 'Resuelto', fecha_resolucion = ? WHERE id = ?", (fecha_res, row['id']))
                            conn.commit()
                            st.success(f"Ticket #{row['id']} marcado como resuelto.")
                            st.rerun()

        # SUBPESTAÑA HISTORIAL ESTILIZADA
        with subtab_historial:
            st.markdown("<h4 style='color:#4a266d; margin-bottom:15px;'>Registro Histórico de Incidencias</h4>", unsafe_allow_html=True)
            
            df_todos = pd.read_sql_query("SELECT * FROM tickets ORDER BY id DESC", conn)
            
            if df_todos.empty:
                st.info("No hay registros guardados en la base de datos.")
            else:
                total_registrados = len(df_todos)
                df_resueltos = df_todos[df_todos['estado'] == 'Resuelto']
                total_resueltos = len(df_resueltos)
                
                # Tarjetas resumen
                st.markdown(f"""
                    <div class="kpi-container">
                        <div class="kpi-card">
                            <div class="kpi-value">{total_registrados}</div>
                            <div class="kpi-label">Total Histórico</div>
                        </div>
                        <div class="kpi-card" style="border-bottom: 4px solid #2b7a43;">
                            <div class="kpi-value" style="color: #2b7a43;">{total_resueltos}</div>
                            <div class="kpi-label">Resueltos</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value" style="color: #6a3d9a;">{total_registrados - total_resueltos}</div>
                            <div class="kpi-label">Pendientes</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                col_btn, col_blank = st.columns([1.5, 2.5])
                with col_btn:
                    csv_data = df_todos.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Exportar Reporte Completo (CSV)",
                        data=csv_data,
                        file_name=f"historial_mantenimiento_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                
                st.markdown("<h4 style='color:#4a266d; margin-top:20px; margin-bottom:15px;'>Tickets Solucionados</h4>", unsafe_allow_html=True)
                
                if df_resueltos.empty:
                    st.info("Todavía no hay tickets marcados como resueltos.")
                else:
                    for index, row in df_resueltos.iterrows():
                        cat_str = str(row['categoria']) if row['categoria'] else "💻 Falla General"
                        fecha_res = row['fecha_resolucion'] if row['fecha_resolucion'] else "Completado"
                        nivel_str = str(row['nivel']) if row['nivel'] else "Sin Nivel"
                        
                        st.markdown(f"""
                            <div class="ticket-card prio-resuelto">
                                <div class="ticket-header">
                                    <div>
                                        <span class="badge-id">ID #{row['id']}</span>
                                        <span style="margin-left:10px; font-weight:600; color:#1e293b;">👤 {row['solicitante']}</span>
                                        <span style="color:#64748b; font-size:0.85rem; margin-left:6px;">({nivel_str} - {row['turno']})</span>
                                    </div>
                                    <div>
                                        <span class="badge-prio bg-resuelto">✔ Resuelto</span>
                                        <span class="badge-sector" style="margin-left:8px;">📍 {row['ubicacion']}</span>
                                    </div>
                                </div>
                                <div style="font-size:1rem; color:#334155; line-height:1.4;">
                                    <span style="font-size:1.1rem; margin-right:4px;">{cat_str.split()[0]}</span> 
                                    <strong>[{cat_str.replace(cat_str.split()[0], '').strip()}]:</strong> {row['problema']}
                                </div>
                                <div style="display:flex; justify-content:space-between; font-size:0.75rem; color:#94a3b8; margin-top:10px; border-top:1px dashed #f1edf5; padding-top:8px;">
                                    <span>📅 Reportado: {row['fecha']}</span>
                                    <span>✅ Solucionado: {fecha_res}</span>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)

    elif password_ingresada != "":
        st.error("❌ Código incorrecto. Acceso restringido al departamento técnico.")
