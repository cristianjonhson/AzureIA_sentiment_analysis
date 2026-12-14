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
- python-dotenv

## Estructura del proyecto

```text
AzureIA_sentiment_analysis/
├── .gitignore
├── README.md
├── design_patterns.md
├── docs/
│   ├── architecture.puml
│   └── architecture.svg
├── requirements.txt
├── sentiment_analysis.py
├── src/
│   ├── __init__.py
│   └── sentiment_analysis/
│       ├── __init__.py
│       ├── cli.py
│       ├── client.py
│       ├── config.py
│       ├── presentation.py
│       └── service.py
└── tests/
    ├── test_cli.py
    ├── test_client.py
    ├── test_config.py
    ├── test_presentation.py
    └── test_service.py
```

Archivo lanzador y punto de entrada:

- [sentiment_analysis.py](sentiment_analysis.py)

La lógica de la aplicación está separada en los módulos de
[src/sentiment_analysis](src/sentiment_analysis).

## Arquitectura Visual

La arquitectura y la relación entre buenas prácticas, patrones y pruebas se
documentan con PlantUML:

![Diagrama PlantUML de arquitectura](docs/architecture.svg)

- [Fuente editable del diagrama](docs/architecture.puml)

El diagrama representa:

- `Configuration Object` y `Fail Fast` en `config.py`.
- `Factory` en `client.py`.
- `Dependency Injection`, `Service Layer` y `Protocol` en `service.py`.
- `Presentation Layer` en `presentation.py`.
- Pruebas aisladas por responsabilidad en `tests/`.

Para regenerar la imagen localmente, instala PlantUML y ejecuta:

```bash
plantuml docs/architecture.puml
```

El archivo fuente `.puml` es la referencia editable y el SVG se versiona para
que el diagrama sea visible directamente en GitHub.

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
   - Grupo de recursos: `Prueba-Sentimientos_Dic202`.
5. En los detalles de la instancia, configura:
   - Región: `East US`.
   - Nombre: `lenguaje-sentimientos-dic2026` o un nombre único equivalente.
   - Plan de tarifa: `Free F0`.
6. En **Red**, selecciona **Todas las redes, incluso Internet, pueden acceder a
   este recurso** para permitir las pruebas desde el equipo local.
7. En **Identity**, deja desactivada la identidad administrada porque no se
   habilitarán características personalizadas.
8. Acepta el aviso de IA responsable y pulsa **Revisar y crear**.
9. Cuando finalice el despliegue, abre **Ir al recurso**.

Para este proyecto no habilites características personalizadas ni crees una cuenta
de almacenamiento nueva. El análisis de sentimiento predefinido utiliza
directamente el recurso de Language y el plan `Free F0`.

El nivel `F0` está limitado a un recurso gratuito de este tipo por suscripción.
Si no aparece en el formulario, busca primero el recurso `F0` existente dentro
del grupo de recursos y reutiliza sus credenciales. No selecciones `S0` para este
proyecto, porque es un plan de pago.

Para verificar los recursos desde **Azure Cloud Shell**:

```bash
SUBSCRIPTION_ID=$(az account show --query id --output tsv)
RESOURCE_GROUP="Prueba-Sentimientos_Dic202"

az cognitiveservices account list \
  --subscription "$SUBSCRIPTION_ID" \
  --query "[].{nombre:name,tipo:kind,plan:sku.name,grupo:resourceGroup,estado:properties.provisioningState}" \
  --output table
```

Si el recurso no aparece como activo, comprueba si está eliminado temporalmente:

```bash
az cognitiveservices account list-deleted \
  --subscription "$SUBSCRIPTION_ID" \
  --output table
```

Si aparece `lenguaje-sentimientos-dic2026` como `TextAnalytics`, recupéralo sin
crear otro recurso ni seleccionar `S0`:

```bash
az cognitiveservices account recover \
  --name lenguaje-sentimientos-dic2026 \
  --resource-group "$RESOURCE_GROUP" \
  --location eastus
```

Confirma que el recurso recuperado está operativo y conserva el plan gratuito:

```bash
az cognitiveservices account show \
  --name lenguaje-sentimientos-dic2026 \
  --resource-group "$RESOURCE_GROUP" \
  --query "{nombre:name,tipo:kind,plan:sku.name,endpoint:properties.endpoint,estado:properties.provisioningState}" \
  --output json
```

La cuenta `StorageV2` solo es necesaria si se habilitan características
personalizadas, como clasificación de texto personalizada o reconocimiento de
entidades con nombre personalizado. En ese caso debe crearse previamente desde
Azure Cloud Shell con `--kind StorageV2` y seleccionarse como cuenta existente.

### Estado actual confirmado en Azure

La configuración validada para este proyecto es:

| Recurso | Nombre | Estado | Plan o SKU | Uso |
| --- | --- | --- | --- | --- |
| Azure AI Language | `lenguaje-sentimientos-dic2026` | `Succeeded` | `F0` | Usado por la aplicación |
| Azure Storage | `almsentdic26cj847` | `Succeeded` | `StorageV2 / Standard_LRS` | No necesario para este flujo |

El recurso Language usa red pública habilitada, identidad administrada no
asignada y este endpoint:

```text
https://lenguaje-sentimientos-dic2026.cognitiveservices.azure.com/
```

La cuenta de almacenamiento se creó durante un intento anterior de despliegue,
pero no está asociada al flujo actual de análisis de sentimiento. Azure Storage
puede generar costos aunque no se use; si no se habilitarán características
personalizadas, elimínala desde Cloud Shell:

```bash
az storage account delete \
  --name almsentdic26cj847 \
  --resource-group Prueba-Sentimientos_Dic202 \
  --yes
```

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

También puedes obtener una clave desde Cloud Shell. No compartas ni publiques la
salida de este comando:

```bash
az cognitiveservices account keys list \
  --name lenguaje-sentimientos-dic2026 \
  --resource-group "$RESOURCE_GROUP" \
  --query key1 \
  --output tsv
```

El recurso `F0` no cambia automáticamente a `S0` al superar su cuota. Las
solicitudes adicionales se limitan o rechazan. El grupo de recursos y el recurso
Language `F0` no generan cargos dentro de su cuota; una cuenta `StorageV2`, en
cambio, puede generar costos y no es necesaria para este proyecto.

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

El proyecto incluye pruebas unitarias separadas por responsabilidad para:

- configuración y validaciones de entorno;
- creación del cliente Azure;
- construcción de documentos y servicio de análisis;
- presentación de resultados y errores;
- argumentos y orquestación del CLI.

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
