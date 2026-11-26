# Skill: Crear CRUD de Entidades Maestras

Esta skill proporciona las instrucciones y la estructura necesaria para crear nuevos módulos CRUD para entidades maestras (ej. Proveedores, Vendedores, Marcas, Clientes) siguiendo el patrón de arquitectura hexagonal del proyecto.

## Estructura de Archivos Requerida
Para cada nueva entidad `{entidad}`, se deben crear los siguientes archivos:

### 1. Dominio
- `src/domain/entities/{entidad}.py`: Definición de la clase de entidad pura de negocio.
- `src/domain/repositories/{entidad}_repository.py`: Interfaz abstracta que define las operaciones permitidas (obtener, crear, actualizar, eliminar).

### 2. Infraestructura
- `src/infraestructura/models/{entidad}.py`: Modelos de datos para persistencia (mapeo a tablas/colecciones).
- `src/infraestructura/repositories/{entidad}_repository.py`: Implementación concreta del repositorio usando el cliente de base de datos.
- `src/infraestructura/adapters/requests/{entidad}_request.py`: Esquemas Pydantic para validación de entrada (Request Body y Query Params).
- `src/infraestructura/api/{entidad}_api.py`: Definición de endpoints FastAPI, rutas y lógica de control de la petición.
- `src/infraestructura/services/{entidad}_service.py`: Lógica de negocio intermedia que coordina entre el repositorio y la API (validaciones complejas, reglas de negocio).

## Flujo de Datos del CRUD
1. **Request**: El cliente envía datos a un endpoint en `{entidad}_api.py`.
2. **Validación**: Se valida contra el esquema definido en `{entidad}_request.py`.
3. **Servicio**: La API llama a una función en `{entidad}_service.py` para procesar la lógica de negocio.
4. **Repositorio**: El servicio utiliza las funciones del repositorio en `{entidad}_repository.py` para interactuar con la base de datos.
5. **Modelo**: El repositorio usa los modelos en `{entidad}.py` (infraestructura) para construir las consultas.

## Guía de Implementación Paso a Paso
1. **Definir Entidad**: Crear el archivo en `domain/entities/` y definir sus atributos básicos.
2. **Contrato del Repositorio**: Definir la interfaz en `domain/repositories/`.
3. **Modelos de Datos**: Crear los modelos en `infraestructura/models/` que coincidan con la tabla de la base de datos.
4. **Implementar Repositorio**: Escribir las consultas SQL/Supabase en `infraestructura/repositories/`.
5. **Esquemas Pydantic**: Definir los objetos de entrada en `infraestructura/adapters/requests/` (separando creación de actualización).
6. **Servicio de Negocio**: Implementar la lógica en `infraestructura/services/`, asegurando que se respeten las reglas de negocio antes de llamar al repositorio.
7. **API Endpoints**: Exponer los endpoints en `infraestructura/api/` conectándolos con el servicio correspondiente.

## Reglas de Oro
- **DRY (Don't Repeat Yourself)**: Reutilizar modelos y servicios existentes si la lógica es similar.
- **Separación de Responsabilidades**: La API solo maneja peticiones; el Servicio solo maneja lógica; el Repositorio solo maneja persistencia.
- **Tipado Estricto**: Utilizar tipos de Python en todas las funciones y variables.
