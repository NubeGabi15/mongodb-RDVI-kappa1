import streamlit as st
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime
from pymongo import MongoClient

# Configuración de la página
st.set_page_config(
    page_title="Sistema de Recomendación - Arquitectura Kappa", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Función para inicializar conexión a MongoDB
@st.cache_resource
def init_mongodb():
    """Inicializa la conexión a MongoDB"""
    try:
        # Conexión directa a MongoDB con parámetros SSL
        client = MongoClient(
            "mongodb+srv://nubeguti15_db_user:K4$nub***32@rdvi-k.jnt5lz7.mongodb.net/?appName=RDVI-K",
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
            socketTimeoutMS=10000,
            tls=True,
            tlsAllowInvalidCertificates=True
        )
        
        db = client["kappa_system"]
        
        # Verificar conexión
        client.admin.command('ping')
        return db
    except Exception as e:
        st.error(f"Error al conectar con MongoDB: {e}")
        return None

# Inicializar MongoDB
db = init_mongodb()

# Inicializar colecciones (serán None si no hay conexión)
event_stream_collection = None
ratings_collection = None
similarity_collection = None
metrics_collection = None

if db is not None:
    # Colecciones para las 2 capas de Kappa
    event_stream_collection = db["event_stream"]  # CAPA 1: Stream Layer
    ratings_collection = db["ratings"]  # CAPA 2: Serving Layer - Vista materializada
    similarity_collection = db["similarity"]  # CAPA 2: Serving Layer - Vista materializada
    metrics_collection = db["metrics"]  # Métricas del sistema

# CSS profesional
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        border-radius: 8px;
        padding: 12px 28px;
        font-size: 15px;
        font-weight: 600;
        border: none;
        box-shadow: 0 4px 12px rgba(17, 153, 142, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(17, 153, 142, 0.5);
    }
    
    .card {
        background: white;
        border-radius: 12px;
        padding: 24px;
        margin: 16px 0;
        box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    
    .card:hover {
        box-shadow: 0 8px 24px rgba(0,0,0,0.15);
        transform: translateY(-2px);
    }
    
    .header-card {
        background: white;
        border-radius: 16px;
        padding: 32px;
        margin: 24px 0;
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
        text-align: center;
    }
    
    .layer-card {
        background: white;
        border-radius: 12px;
        padding: 24px;
        margin: 16px 0;
        box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        border-left: 6px solid #11998e;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    .stream-indicator {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        border-radius: 20px;
        padding: 6px 16px;
        font-size: 12px;
        font-weight: 600;
        display: inline-block;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    .recommendation-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        margin: 12px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        transition: all 0.3s ease;
        border-left: 4px solid transparent;
    }
    
    .recommendation-card:hover {
        box-shadow: 0 4px 16px rgba(0,0,0,0.12);
        transform: translateX(4px);
    }
    
    .progress-bar {
        background: #f0f0f0;
        border-radius: 8px;
        height: 8px;
        overflow: hidden;
        margin-top: 12px;
    }
    
    .progress-fill {
        height: 8px;
        border-radius: 8px;
        transition: width 0.5s ease;
    }
    
    .event-log {
        background: #f8f9fa;
        border-left: 3px solid #11998e;
        padding: 12px;
        border-radius: 8px;
        margin: 8px 0;
        font-size: 13px;
    }
    
    .stat-value {
        font-size: 28px;
        font-weight: 700;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

# Título
st.markdown("""
    <div class='header-card'>
        <h1 style='font-size: 42px; margin: 0; color: #11998e; font-weight: 700;'>
            Sistema de Recomendación de Videos Infantiles
        </h1>
        <p style='font-size: 18px; color: #666; margin: 16px 0 0 0; font-weight: 500;'>
            Arquitectura Kappa - 2 Capas + MongoDB
        </p>
        <div style='margin-top: 16px;'>
            <span class='stream-indicator'>🔴 STREAMING EN VIVO + PERSISTENCIA</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Datos
videos_musicales = [
    "La Vaca Lola - Granja de Zenón",
    "Bartolito - Granja de Zenón",
    "Baby Shark - Pinkfong",
    "Las Ruedas del Autobús - ChuChu TV",
    "Cinco Monitos - Chu Chu Wa",
    "Canción del Arcoíris - Bebé Juan",
    "Soy una Taza - Cantando con Adriana",
    "Estrellita Dónde Estás - Plim Plim",
    "El Payaso Plin Plin - Gallina Pintadita",
    "La Abeja - Cantajuegos",
    "El León - Pequeño Leo",
    "Los Colores - Pocoyó",
    "El Tren de los Números - Mundo Canticuentos",
    "Do Re Mi - Sonido Kids",
    "La Primavera - El Reino Infantil"
]

usuarios = [
    "Valentina", "Sebastián", "Martina", "Diego", 
    "Camila", "Matías", "Lucía", "Benjamín"
]

# Funciones para cargar datos desde MongoDB
def load_ratings_from_db():
    """Carga la matriz de calificaciones desde MongoDB"""
    if ratings_collection is None:
        # Si no hay conexión, crear matriz por defecto
        return pd.DataFrame(
            np.random.randint(3, 6, size=(len(usuarios), len(videos_musicales))),
            index=usuarios,
            columns=videos_musicales
        )
    
    try:
        ratings_doc = ratings_collection.find_one({"_id": "current_ratings"})
        if ratings_doc:
            # Reconstruir DataFrame desde el documento
            ratings_dict = ratings_doc['data']
            df = pd.DataFrame(ratings_dict)
            return df
        else:
            # Si no existe, crear matriz inicial
            df = pd.DataFrame(
                np.random.randint(3, 6, size=(len(usuarios), len(videos_musicales))),
                index=usuarios,
                columns=videos_musicales
            )
            save_ratings_to_db(df)
            return df
    except Exception as e:
        st.error(f"Error al cargar calificaciones: {e}")
        return pd.DataFrame()

def save_ratings_to_db(ratings_df):
    """Guarda la matriz de calificaciones en MongoDB"""
    if ratings_collection is None:
        return
    
    try:
        ratings_dict = ratings_df.to_dict()
        ratings_collection.update_one(
            {"_id": "current_ratings"},
            {"$set": {"data": ratings_dict, "last_updated": datetime.now()}},
            upsert=True
        )
    except Exception as e:
        st.error(f"Error al guardar calificaciones: {e}")

def load_similarity_from_db():
    """Carga la matriz de similitud desde MongoDB"""
    if similarity_collection is None:
        return None
    
    try:
        similarity_doc = similarity_collection.find_one({"_id": "current_similarity"})
        if similarity_doc:
            similarity_dict = similarity_doc['data']
            df = pd.DataFrame(similarity_dict)
            return df
        else:
            return None
    except Exception as e:
        st.error(f"Error al cargar similitud: {e}")
        return None

def save_similarity_to_db(similarity_df):
    """Guarda la matriz de similitud en MongoDB"""
    if similarity_collection is None:
        return
    
    try:
        similarity_dict = similarity_df.to_dict()
        similarity_collection.update_one(
            {"_id": "current_similarity"},
            {"$set": {"data": similarity_dict, "last_updated": datetime.now()}},
            upsert=True
        )
    except Exception as e:
        st.error(f"Error al guardar similitud: {e}")

def get_total_events():
    """Obtiene el total de eventos del stream"""
    if event_stream_collection is None:
        return 0
    try:
        return event_stream_collection.count_documents({})
    except:
        return 0

def get_recent_events(limit=15):
    """Obtiene los eventos más recientes del stream"""
    if event_stream_collection is None:
        return []
    try:
        events = list(event_stream_collection.find().sort("timestamp", -1).limit(limit))
        return events
    except:
        return []

def get_metrics():
    """Obtiene las métricas del sistema"""
    if metrics_collection is None:
        return {"processing_times": [], "total_events": 0}
    try:
        metrics_doc = metrics_collection.find_one({"_id": "system_metrics"})
        if metrics_doc:
            return metrics_doc
        else:
            return {"processing_times": [], "total_events": 0}
    except:
        return {"processing_times": [], "total_events": 0}

def update_metrics(processing_time):
    """Actualiza las métricas del sistema"""
    if metrics_collection is None:
        return
    try:
        metrics_collection.update_one(
            {"_id": "system_metrics"},
            {
                "$push": {
                    "processing_times": {
                        "$each": [processing_time],
                        "$slice": -100  # Mantener solo los últimos 100
                    }
                },
                "$inc": {"total_events": 1}
            },
            upsert=True
        )
    except Exception as e:
        st.error(f"Error al actualizar métricas: {e}")

# Inicializar estado desde MongoDB
if 'initialized' not in st.session_state:
    st.session_state.ratings = load_ratings_from_db()
    similarity = load_similarity_from_db()
    if similarity is None or similarity.empty:
        st.session_state.similarity = pd.DataFrame(
            cosine_similarity(st.session_state.ratings.T),
            index=videos_musicales,
            columns=videos_musicales
        )
        save_similarity_to_db(st.session_state.similarity)
    else:
        st.session_state.similarity = similarity
    
    st.session_state.initialized = True

def process_stream_event(event):
    """CAPA 1: Procesa evento en el stream y actualiza CAPA 2 en MongoDB"""
    if event_stream_collection is None:
        st.error("No hay conexión con MongoDB")
        return False
    
    start_time = datetime.now()
    
    try:
        # CAPA 1: Agregar al stream inmutable en MongoDB
        event_doc = {
            "event_id": event['event_id'],
            "timestamp": event['timestamp'],
            "usuario": event['usuario'],
            "video": event['video'],
            "calificacion": event['calificacion'],
            "tipo": event['tipo']
        }
        event_stream_collection.insert_one(event_doc)
        
        # CAPA 2: Actualizar vistas materializadas
        st.session_state.ratings.loc[event['usuario'], event['video']] = event['calificacion']
        save_ratings_to_db(st.session_state.ratings)
        
        # Recalcular similitud
        st.session_state.similarity = pd.DataFrame(
            cosine_similarity(st.session_state.ratings.T),
            index=videos_musicales,
            columns=videos_musicales
        )
        save_similarity_to_db(st.session_state.similarity)
        
        # Actualizar métricas
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        update_metrics(processing_time)
        
        return True
    except Exception as e:
        st.error(f"Error al procesar evento: {e}")
        return False

# Cargar métricas
metrics = get_metrics()
total_events = get_total_events()
processing_times = metrics.get('processing_times', [])

# Sidebar
with st.sidebar:
    st.markdown("""
        <div style='background: white; border-radius: 12px; padding: 20px; margin: 16px 0; 
                    box-shadow: 0 2px 8px rgba(0,0,0,0.08);'>
            <h2 style='color: #11998e; text-align: center; margin: 0; font-size: 24px;'>
                Arquitectura Kappa
            </h2>
            <p style='text-align: center; color: #666; font-size: 12px; margin-top: 8px;'>
                + MongoDB Persistencia
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Descripción de las 2 capas
    st.markdown("""
        <div style='background: white; border-radius: 12px; padding: 20px; margin: 16px 0; 
                    box-shadow: 0 2px 8px rgba(0,0,0,0.08);'>
            <h3 style='color: #11998e; font-size: 16px; margin-bottom: 12px;'>
                📊 CAPA 1: STREAM
            </h3>
            <p style='font-size: 13px; color: #666; margin: 0;'>
                Log de eventos inmutable en MongoDB. Fuente única de verdad.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
        <div style='background: white; border-radius: 12px; padding: 20px; margin: 16px 0; 
                    box-shadow: 0 2px 8px rgba(0,0,0,0.08);'>
            <h3 style='color: #11998e; font-size: 16px; margin-bottom: 12px;'>
                🎯 CAPA 2: SERVICIO
            </h3>
            <p style='font-size: 13px; color: #666; margin: 0;'>
                Vistas materializadas en MongoDB actualizadas en tiempo real.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Métricas
    st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size: 14px; opacity: 0.9;'>EVENTOS EN STREAM</div>
            <div class='stat-value'>{total_events}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    avg_processing = np.mean(processing_times) if processing_times else 0
    st.markdown(f"""
        <div class='metric-card'>
            <div style='font-size: 14px; opacity: 0.9;'>LATENCIA PROMEDIO</div>
            <div class='stat-value'>{avg_processing:.1f}ms</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Indicador de conexión MongoDB
    if db is not None:
        st.markdown("""
            <div style='background: #4CAF50; color: white; border-radius: 8px; 
                        padding: 12px; text-align: center; margin-top: 16px;'>
                ✅ MongoDB Conectado
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style='background: #f44336; color: white; border-radius: 8px; 
                        padding: 12px; text-align: center; margin-top: 16px;'>
                ❌ MongoDB Desconectado
            </div>
            """, unsafe_allow_html=True)

# Tabs - Organizadas por las 2 capas
tab1, tab2, tab3 = st.tabs([
    "🔄 Ingresar Evento al Stream", 
    "📊 CAPA 1: Stream Layer",
    "🎯 CAPA 2: Serving Layer"
])

with tab1:
    st.markdown("<h2 style='color: white;'>Agregar Evento al Stream</h2>", unsafe_allow_html=True)
    
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        st.markdown("**Usuario**")
        selected_usuario = st.selectbox("Seleccione un usuario", usuarios, key="user_select", label_visibility="collapsed")
    
    with col2:
        st.markdown("**Video Musical**")
        selected_video = st.selectbox("Seleccione un video", videos_musicales, key="video_select", label_visibility="collapsed")
    
    with col3:
        st.markdown("**Calificación**")
        nueva_calificacion = st.slider("", 1, 5, 5, key="rating_slider", label_visibility="collapsed")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_button = st.columns([3, 1, 3])
    with col_button[1]:
        if st.button("Publicar Evento", use_container_width=True):
            if db is None:
                st.error("❌ No hay conexión con MongoDB")
            else:
                # Crear evento
                event = {
                    'event_id': total_events + 1,
                    'timestamp': datetime.now(),
                    'usuario': selected_usuario,
                    'video': selected_video,
                    'calificacion': nueva_calificacion,
                    'tipo': 'rating'
                }
                
                # Procesar en el stream
                if process_stream_event(event):
                    st.success(f"✅ Evento #{event['event_id']} guardado en MongoDB")
                    st.rerun()
                else:
                    st.error("❌ Error al guardar el evento")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Explicación del flujo
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
        <div class='card'>
            <h3 style='color: #11998e;'>Flujo de Procesamiento Kappa + MongoDB</h3>
            <div style='display: flex; align-items: center; justify-content: space-around; margin-top: 20px;'>
                <div style='text-align: center;'>
                    <div style='background: #11998e; color: white; border-radius: 50%; 
                                width: 60px; height: 60px; display: flex; align-items: center; 
                                justify-content: center; margin: 0 auto; font-size: 24px;'>1</div>
                    <div style='margin-top: 12px; font-weight: 600;'>Evento Nuevo</div>
                    <div style='color: #666; font-size: 13px;'>Se publica al stream</div>
                </div>
                <div style='font-size: 24px; color: #11998e;'>→</div>
                <div style='text-align: center;'>
                    <div style='background: #38ef7d; color: white; border-radius: 50%; 
                                width: 60px; height: 60px; display: flex; align-items: center; 
                                justify-content: center; margin: 0 auto; font-size: 24px;'>2</div>
                    <div style='margin-top: 12px; font-weight: 600;'>MongoDB Stream</div>
                    <div style='color: #666; font-size: 13px;'>Log inmutable</div>
                </div>
                <div style='font-size: 24px; color: #11998e;'>→</div>
                <div style='text-align: center;'>
                    <div style='background: #FFA726; color: white; border-radius: 50%; 
                                width: 60px; height: 60px; display: flex; align-items: center; 
                                justify-content: center; margin: 0 auto; font-size: 24px;'>3</div>
                    <div style='margin-top: 12px; font-weight: 600;'>MongoDB Views</div>
                    <div style='color: #666; font-size: 13px;'>Vistas actualizadas</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    st.markdown("<h2 style='color: white;'>CAPA 1: Stream Layer (MongoDB)</h2>", unsafe_allow_html=True)
    
    st.markdown("<div class='layer-card'>", unsafe_allow_html=True)
    st.markdown("### Log de Eventos Inmutable")
    st.caption("Fuente única de verdad - Los eventos nunca se modifican ni eliminan")
    
    recent_events = get_recent_events(15)
    
    if recent_events:
        for event in recent_events:
            timestamp_str = event['timestamp'].strftime('%H:%M:%S')
            st.markdown(f"""
                <div class='event-log'>
                    <strong>[{timestamp_str}]</strong> 
                    Event #{event['event_id']} | 
                    <strong style='color: #11998e;'>{event['usuario']}</strong> → 
                    <strong>{event['video']}</strong> → 
                    <strong style='color: #f5576c;'>{event['calificacion']}/5</strong>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("📭 El stream está vacío. Publica el primer evento para comenzar.")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Estadísticas del stream
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
            <div class='card' style='text-align: center;'>
                <div style='font-size: 14px; color: #666; margin-bottom: 8px;'>TOTAL EVENTOS</div>
                <div style='font-size: 36px; font-weight: 700; color: #11998e;'>
                    {total_events}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        try:
            unique_users = len(event_stream_collection.distinct("usuario")) if event_stream_collection else 0
        except:
            unique_users = 0
        st.markdown(f"""
            <div class='card' style='text-align: center;'>
                <div style='font-size: 14px; color: #666; margin-bottom: 8px;'>USUARIOS ACTIVOS</div>
                <div style='font-size: 36px; font-weight: 700; color: #11998e;'>{unique_users}</div>
            </div>
            """, unsafe_allow_html=True)
    
    with col3:
        try:
            unique_videos = len(event_stream_collection.distinct("video")) if event_stream_collection else 0
        except:
            unique_videos = 0
        st.markdown(f"""
            <div class='card' style='text-align: center;'>
                <div style='font-size: 14px; color: #666; margin-bottom: 8px;'>VIDEOS CALIFICADOS</div>
                <div style='font-size: 36px; font-weight: 700; color: #11998e;'>{unique_videos}</div>
            </div>
            """, unsafe_allow_html=True)

with tab3:
    st.markdown("<h2 style='color: white;'>CAPA 2: Serving Layer (MongoDB)</h2>", unsafe_allow_html=True)
    
    # Subtabs para las diferentes vistas materializadas
    subtab1, subtab2, subtab3 = st.tabs([
        "Matriz de Calificaciones",
        "Sistema de Recomendaciones",
        "Análisis y Métricas"
    ])
    
    with subtab1:
        st.markdown("<div class='layer-card'>", unsafe_allow_html=True)
        st.markdown("### Vista Materializada: Calificaciones (MongoDB)")
        st.caption("Actualizada automáticamente con cada evento del stream")
        
        def color_ratings(val):
            if val == 5:
                return 'background-color: #11998e; color: white; font-weight: 600;'
            elif val == 4:
                return 'background-color: #38ef7d; color: white; font-weight: 600;'
            elif val == 3:
                return 'background-color: #FFA726; color: white; font-weight: 600;'
            else:
                return 'background-color: #E0E0E0; color: black;'
        
        st.dataframe(
            st.session_state.ratings.style.applymap(color_ratings),
            use_container_width=True,
            height=400
        )
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("<div class='layer-card'>", unsafe_allow_html=True)
        st.markdown("### Vista Materializada: Similitud entre Videos (MongoDB)")
        st.caption("Recalculada en tiempo real usando similitud coseno")
        
        st.dataframe(
            st.session_state.similarity.round(3),
            use_container_width=True,
            height=350
        )
        st.markdown("</div>", unsafe_allow_html=True)
    
    with subtab2:
        st.markdown("<div class='layer-card'>", unsafe_allow_html=True)
        st.markdown("### Sistema de Recomendaciones")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("**Video de Referencia**")
            video_base = st.selectbox("Seleccione", videos_musicales, key="base_video", label_visibility="collapsed")
            
            st.markdown(f"""
                <div style='background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                            color: white; padding: 24px; border-radius: 12px; 
                            text-align: center; margin-top: 20px;'>
                    <div style='font-size: 14px; opacity: 0.9;'>SELECCIONADO</div>
                    <div style='font-size: 16px; font-weight: 600; margin-top: 8px;'>{video_base}</div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("**Top 5 Recomendaciones**")
            recommendations = st.session_state.similarity[video_base].sort_values(ascending=False)[1:6]
            
            for i, (video, score) in enumerate(recommendations.items(), 1):
                score_percentage = int(score * 100)
                
                if score >= 0.95:
                    color = "#11998e"
                elif score >= 0.85:
                    color = "#38ef7d"
                else:
                    color = "#FFA726"
                
                st.markdown(f"""
                <div class='recommendation-card'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <div>
                            <strong style='font-size: 16px;'>{i}. {video}</strong>
                        </div>
                        <div style='font-size: 14px; color: {color}; font-weight: 600;'>
                            Similaridad: {score_percentage}%
                        </div>
                    </div>
                    <div class='progress-bar'>
                        <div class='progress-fill' style='width: {score_percentage}%; background: {color};'></div>
                    </div>""")