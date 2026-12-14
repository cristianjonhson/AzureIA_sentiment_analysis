# Azure IA Sentiment Analysis

Proyecto de ejemplo en Python para analizar sentimiento en español usando **Azure AI Language (Text Analytics)**.

El script procesa un texto, calcula el sentimiento general (positivo, neutral y negativo), analiza cada oración y activa **Opinion Mining** para extraer elementos evaluados y valoraciones asociadas.

## Tabla de contenido

- [Descripción del proyecto](#descripción-del-proyecto)
- [Tecnologías](#tecnologías)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Requisitos](#requisitos)
- [Configuración](#configuración)
- [Microsoft Foundry y Azure AI Language](#microsoft-foundry-y-azure-ai-language)
- [Instalación](#instalación)
- [Cómo ejecutarlo](#cómo-ejecutarlo)
- [Pruebas unitarias](#pruebas-unitarias)
- [Salida esperada](#salida-esperada)
- [Solución de problemas](#solución-de-problemas)
- [Patrones de diseño](#patrones-de-diseño)
- [Mejoras recomendadas](#mejoras-recomendadas)

## Descripción del proyecto

Este repositorio implementa un flujo básico de análisis de sentimiento con Azure:

1. Lee credenciales y endpoint desde variables de entorno.
2. Valida la configuración para evitar endpoints incorrectos.
3. Envía un documento en español al servicio de Azure AI Language.
4. Muestra:
   - Sentimiento general del documento.
   - Puntuaciones de confianza (positivo/neutral/negativo).
   - Resultados por oración.
   - Opiniones detectadas con Opinion Mining.

## Tecnologías

- Python
- Azure AI Text Analytics SDK
- Azure Core SDK

Dependencias principales (ver [requirements.txt](requirements.txt)):

- azure-ai-textanalytics
- azure-core
- requests

## Estructura del proyecto

```text
AzureIA_sentiment_analysis/
├── .gitignore
├── README.md
├── design_patterns.md
├── requirements.txt
├── sentiment_analysis.py
└── tests/
    └── test_sentiment_analysis.py
```

Archivo principal de ejecución:

- [sentiment_analysis.py](sentiment_analysis.py)

## Requisitos

- Python 3.10 o superior (recomendado)
- Cuenta de Azure con recurso **Azure AI Language**
- Credenciales del recurso:
  - `LANGUAGE_ENDPOINT`
  - `LANGUAGE_KEY`

## Configuración

### 1) Crear el recurso de Servicio de Lenguaje

Desde el portal de Azure:

1. Abre **Microsoft Foundry**.
2. En el menú lateral, selecciona **Servicio de Lenguaje** dentro de
   **Single-capability**.
3. Pulsa **Crear**.
4. Selecciona la suscripción y el grupo de recursos. Por ejemplo:
   - Suscripción: `Suscripción de Azure 1`.
   - Grupo de recursos: `Prueba-Sentimientos_Dic2026`.
5. En los detalles de la instancia, configura:
   - Región: `East US`.
   - Nombre: `lenguaje-sentimientos-dic2026` o un nombre único equivalente.
   - Plan de tarifa: `Free F0`.
6. Si el formulario solicita una cuenta de almacenamiento para características
   personalizadas, selecciona **Nueva cuenta de almacenamiento** y configura:
   - Nombre: único, solo minúsculas y números, con un máximo de 24 caracteres.
   - Tipo: `StorageV2` / `GPv2`.
   - Rendimiento: `Estándar`.
   - Redundancia: `Standard_LRS`.
   - Región: `East US`.
7. En **Red**, selecciona **Todas las redes, incluso Internet, pueden acceder a
   este recurso** para permitir las pruebas desde el equipo local.
8. En **Identity**, activa **Identidad administrada asignada por el sistema**.
   No es necesario agregar una identidad asignada por el usuario.
9. Acepta el aviso de IA responsable y pulsa **Revisar y crear**.
10. Cuando finalice el despliegue, abre **Ir al recurso**.

La cuenta de almacenamiento y la identidad administrada son necesarias cuando
están habilitadas las características personalizadas, como clasificación de texto
personalizada o reconocimiento de entidades con nombre personalizado. Para el
análisis de sentimiento predefinido del script no se utilizan directamente, pero
forman parte de la configuración del recurso creada en el portal.

#### Alternativa recomendada: Azure Cloud Shell

Si el formulario del portal intenta crear la cuenta como **Blobs en páginas** o
falla con `AccountKindNotSupported`, crea primero una cuenta `StorageV2` desde
**Azure Cloud Shell**. Sustituye los nombres por los de tu suscripción:

```bash
az storage account create \
  --name almsentdic26cj847 \
  --resource-group Prueba-Sentimientos_Dic202 \
  --location eastus \
  --sku Standard_LRS \
  --kind StorageV2 \
  --access-tier Hot \
  --https-only true \
  --min-tls-version TLS1_2 \
  --allow-blob-public-access false
```

Comprueba que la cuenta se creó con el tipo correcto:

```bash
az storage account show \
  --name almsentdic26cj847 \
  --resource-group Prueba-Sentimientos_Dic202 \
  --query "{tipo:kind, redundancia:sku.name}" \
  --output table
```

La salida debe indicar `StorageV2` y `Standard_LRS`. Después, en la creación del
recurso de Language, selecciona **Cuenta de almacenamiento existente** y elige
esta cuenta, en lugar de permitir que el asistente la cree automáticamente.

### 2) Obtener endpoint y key

Dentro del recurso creado:

1. Abre **Claves y punto de conexión**.
2. Copia el valor de **Endpoint**; debe comenzar con `https://`.
3. Copia `KEY 1` o `KEY 2`.

Importante:

- Usa el endpoint del recurso de **Servicio de Lenguaje**.
- No uses el endpoint del proyecto Foundry con una ruta como
  `/api/projects/<proyecto>`.

El archivo [.env.example](.env.example) contiene una plantilla sin secretos. Para
usarla localmente, crea `.env` a partir de esa plantilla y completa sus valores:

```bash
cp .env.example .env
```

La aplicación carga automáticamente `.env` mediante `python-dotenv`.

### Microsoft Foundry y Azure AI Language

Microsoft Foundry puede mostrar dos tipos de endpoints que no son intercambiables:

| Uso | Endpoint | Cliente del proyecto |
| --- | --- | --- |
| Azure AI Language / Foundry Tools | `https://<recurso>.cognitiveservices.azure.com` | `TextAnalyticsClient` |
| Proyecto Microsoft Foundry | `https://<recurso>.services.ai.azure.com/api/projects/<proyecto>` | `AIProjectClient` |

Este repositorio analiza sentimiento mediante `azure-ai-textanalytics`, por lo que
requiere el primer endpoint. El segundo se utilizaría para modelos, agentes y
operaciones propias del proyecto Foundry, y no debe configurarse en
`LANGUAGE_ENDPOINT`.

El parámetro `--language` indica el código del idioma del documento, por ejemplo
`es`, `en` o `zh-Hans`; no es el nombre del proyecto ni una parte del endpoint.

Para un proyecto Foundry independiente, el endpoint se consulta en la información
del proyecto y se utiliza con el SDK `azure-ai-projects`, autenticado normalmente
con Microsoft Entra ID. Esa integración no forma parte del flujo actual porque
Sentiment Analysis usa el SDK específico de Language.

### 3) Definir variables de entorno

#### macOS / Linux (bash o zsh)

```bash
export LANGUAGE_ENDPOINT="https://TU-RECURSO.cognitiveservices.azure.com/"
export LANGUAGE_KEY="TU_CLAVE"
```

No guardes claves reales en el repositorio. El archivo `.env` está excluido por
`.gitignore`; en producción se recomienda Microsoft Entra ID, identidad administrada
o Azure Key Vault. Si también defines variables en la terminal, esas variables
conservan prioridad sobre los valores del archivo `.env`.

#### Windows PowerShell

```powershell
$env:LANGUAGE_ENDPOINT="https://TU-RECURSO.cognitiveservices.azure.com/"
$env:LANGUAGE_KEY="TU_CLAVE"
```

## Instalación

### 1) Crear entorno virtual

#### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Instalar dependencias

```bash
pip install -r requirements.txt
```

## Cómo ejecutarlo

Con el entorno virtual activo y variables configuradas:

```bash
python sentiment_analysis.py
```

Tambien puedes pasar texto e idioma por parametros:

```bash
python sentiment_analysis.py --text "El servicio fue rapido, pero la app fallo dos veces" --language es
```

Parametros disponibles:

- `--text`: texto a analizar.
- `--language`: codigo de idioma (por ejemplo, `es`, `en`, `pt`).

## Pruebas unitarias

El proyecto incluye pruebas unitarias minimas para:

- `create_client`
- `build_documents`

Ejecucion:

```bash
python -m unittest discover -s tests -v
```

## Salida esperada

El script imprime en consola secciones similares a:

- RESULTADO GENERAL
  - sentimiento total del documento
  - puntuaciones de confianza
- RESULTADO POR ORACIÓN
  - sentimiento por oración
  - puntuaciones por oración
  - opiniones detectadas (objetivo + valoración)

## Solución de problemas

### Error: Faltan variables LANGUAGE_ENDPOINT o LANGUAGE_KEY

Define ambas variables de entorno antes de ejecutar.

### Error: LANGUAGE_ENDPOINT debe comenzar con https://

Revisa el valor del endpoint y elimina prefijos o texto extra.

### Error: Se configuró el endpoint del proyecto Foundry

Estás usando un endpoint de proyecto. Sustitúyelo por el endpoint del recurso Azure AI Language.

### Error al comunicarse con Azure Language

Verifica:

- conexión de red
- validez de la clave
- endpoint correcto
- permisos del recurso en Azure

## Patrones de diseño

En el código actual se aplican principalmente estos patrones:

- Factory (Simple Factory): centraliza la creación y validación del cliente de Azure.
- Dependency Injection (por parámetro): la función de análisis recibe el cliente en vez de crearlo internamente.
- Facade/Service Function (ligero): una función orquesta la llamada al SDK y la presentación del resultado.
- Fail Fast / Guard Clauses: validaciones tempranas para errores de configuración.
- Parameter Object Style: argumentos de entrada agrupados en `args` mediante `argparse`.
- Contrato estructural con Protocol: tipado mínimo para las puntuaciones de confianza.

En pruebas unitarias también se aplican:

- Test Double (Fake): reemplazo del SDK de Azure con clases fake para aislar pruebas.
- Fixture con Context Manager: setup/teardown encapsulado para cargar módulos fake y limpiar estado.

Patrón más apropiado para este proyecto hoy:

- Factory combinado con Dependency Injection.

Documento detallado (con justificación y ubicación exacta en código):

- [design_patterns.md](design_patterns.md)

## Mejoras recomendadas

- Leer texto desde argumentos CLI o archivo en lugar de usar texto fijo.
- Soportar múltiples documentos en una sola ejecución.
- Exportar resultados a JSON/CSV.
- Agregar pruebas unitarias para validación y parseo de respuestas.
- Agregar archivo `.env.example` y carga automática de variables con python-dotenv.
- Migrar la autenticación de claves a Microsoft Entra ID con `DefaultAzureCredential`.
- Añadir integración continua para ejecutar pruebas y linting en cada Pull Request.
- Evaluar la migración a una alternativa de Microsoft Foundry antes del retiro
  anunciado de Sentiment Analysis y Opinion Mining el 31 de marzo de 2029.

Referencias oficiales:

- [Quickstart de Sentiment Analysis](https://learn.microsoft.com/en-us/azure/ai-services/language-service/sentiment-opinion-mining/quickstart)
- [SDKs y endpoints de Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview)

## Limpieza técnica aplicada

Se aplico una pasada de limpieza tecnica menor para mejorar mantenibilidad:

- Consistencia de organizacion: separacion de parseo de argumentos, construccion de documentos y analisis.
- Reduccion de warnings potenciales: tipado mas estricto en puntuaciones de confianza.
- Ejecucion mas flexible: soporte de parametros CLI para texto e idioma.
