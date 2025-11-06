# Sistema de Recomendación - Arquitectura Kappa

Sistema de recomendación de videos infantiles usando Arquitectura Kappa (2 capas) con persistencia en MongoDB.

## Características

- **CAPA 1: Stream Layer** - Log de eventos inmutable en MongoDB
- **CAPA 2: Serving Layer** - Vistas materializadas actualizadas en tiempo real
- Sistema de recomendaciones basado en similitud coseno
- Interfaz interactiva con Streamlit

## Instalación

1. Clonar el repositorio:
```bash
git clone https://github.com/tu-usuario/tu-repo.git
cd tu-repo
```

2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

3. Configurar MongoDB:
Crea el archivo `.streamlit/secrets.toml`:
```toml
[mongo]
uri = "tu-uri-de-mongodb"
```

4. Ejecutar la aplicación:
```bash
streamlit run app.py
```

## Tecnologías

- Python 3.8+
- Streamlit
- MongoDB Atlas
- scikit-learn
- pandas
- numpy

## Arquitectura Kappa

Este proyecto implementa la arquitectura Kappa con 2 capas:
- Stream Layer: Registro inmutable de eventos
- Serving Layer: Vistas materializadas para consultas rápidas
```

## Estructura del proyecto:
```
tu-proyecto/
├── app.py                    # Tu código principal
├── requirements.txt          # Este archivo
├── README.md                # Documentación
├── .gitignore               # Archivos a ignorar
└── .streamlit/
    └── secrets.toml         # NO subir a GitHub (está en .gitignore)