# Patrones de diseno en el proyecto

Este documento describe los patrones aplicados en la arquitectura actual y su
relacion con las responsabilidades del codigo.

## Arquitectura

El flujo se divide en capas pequenas:

1. `config.py` carga y valida la configuracion.
2. `client.py` crea el cliente del SDK de Azure.
3. `service.py` ejecuta el caso de uso sin imprimir resultados.
4. `presentation.py` transforma resultados en salida de consola.
5. `cli.py` coordina argumentos, dependencias y codigo de salida.
6. `sentiment_analysis.py` conserva un lanzador pequeno para ejecutar la app.

Esta separacion permite cambiar la presentacion o la autenticacion sin mezclar
esos cambios con la logica de analisis.

La vista grafica de esta arquitectura esta disponible en
[docs/architecture.puml](docs/architecture.puml).

## Patrones de aplicacion

### 1) Configuration Object

`Settings` en [config.py](src/sentiment_analysis/config.py) agrupa el endpoint y
la clave despues de validarlos. Evita que el resto de la aplicacion lea variables
de entorno directamente.

### 2) Factory

`create_client` en [client.py](src/sentiment_analysis/client.py) centraliza la
construccion de `TextAnalyticsClient`. Es el punto adecuado para incorporar
otra estrategia de autenticacion en una etapa posterior.

### 3) Dependency Injection

`analyze_sentiment` recibe un cliente mediante parametro en
[service.py](src/sentiment_analysis/service.py). El servicio no conoce como se
creo el cliente y puede probarse con un doble de prueba.

### 4) Service Layer

El servicio construye documentos, valida el idioma y ejecuta la operacion de
Azure, pero devuelve los resultados sin imprimirlos. Esto permite reutilizarlo
desde CLI, API o procesamiento por lotes.

### 5) Presentation Layer

`render_results` en [presentation.py](src/sentiment_analysis/presentation.py)
concentra la salida de consola. La presentacion no crea clientes ni realiza
llamadas de red.

### 6) Fail Fast / Guard Clauses

`validate_endpoint`, `validate_language` y `load_settings` rechazan pronto una
configuracion incompleta, insegura o incompatible con el SDK de Language.

### 7) Protocol

`SentimentClient` y `ConfidenceScoresLike` definen contratos minimos para las
dependencias externas y mantienen el codigo desacoplado de implementaciones
concretas.

## Patrones en pruebas

### 8) Test Double

Las pruebas inyectan clientes simulados y usan `unittest.mock` para verificar la
construccion del cliente sin red ni credenciales reales.

### 9) Pruebas por responsabilidad

La suite separa configuracion, cliente, servicio y presentacion. Actualmente
cubre configuracion faltante, endpoints invalidos, idiomas invalidos, payloads,
respuestas vacias y errores de documento.

## Decisiones pendientes

- Microsoft Entra ID se incorporara en una rama posterior, sin mezclarlo con esta
  refactorizacion.
- Strategy no se introduce mientras exista un unico proveedor NLP; agregarlo
  ahora aumentaria la complejidad sin una necesidad concreta.
- La salida JSON y el procesamiento por lotes pueden construirse sobre el
  servicio sin modificar el cliente ni la configuracion.
