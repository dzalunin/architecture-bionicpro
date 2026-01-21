# Предложите архитектурное решение и доработайте диаграмму C4 для управления учётными данными пользователя

* [BionicPRO_C4_model.drawio](./task1/BionicPRO_C4_model.drawio.drawio)
* [BionicPRO_C4_model.svg](./task1/BionicPRO_C4_model.drawio.svg)

# Улучшите безопасность существующего приложения, заменив Code Grant на PKCE

## Keycloak

**Включаем принудительное использование в realm**

```sh
    "clients": [
    {
        "clientId": "reports-frontend",
        "enabled": true,
        "publicClient": true,
        "redirectUris": ["http://localhost:3000/*"],
        "webOrigins": ["http://localhost:3000"],
        "standardFlowEnabled": true,
        "implicitFlowEnabled": false,
        "directAccessGrantsEnabled": false,
        "attributes": {
        "pkce.code.challenge.method": "S256", # Алгоритм хеширования
        "pkce.required": "true" # Принудительное использование pkce
        }
    },
```

## Frontend

Дорабатываем компонент App.tsx

```js
# Задаем параметры инициализации провайдера аутентификации
const initOptions = {
    onLoad: "check-sso",
    pkceMethod: "S256", # Тот же аглоритм хеширования произвольного кода
    flow: 'standard',
    checkLoginIframe: false
}

const App: React.FC = () => {
  return (
    <ReactKeycloakProvider 
      authClient={keycloak}
      initOptions={initOptions}>
      <div className="App">
        <ReportPage />
      </div>
    </ReactKeycloakProvider>
  );
};
```

## Проверка

Выполняем логин, смотрим запросы

1. http://localhost:8080/realms/reports-realm/login-actions/authenticate?...

в cookee смотрим значение `KC_RESTART`

```json
{
  "cid": "reports-frontend",
  "pty": "openid-connect",
  "ruri": "http://localhost:3000/",
  "act": "AUTHENTICATE",
  "notes": {
    "scope": "openid",
    "iss": "http://localhost:8080/realms/reports-realm",
    "response_type": "code",
    "code_challenge_method": "S256",
    "redirect_uri": "http://localhost:3000/",
    "state": "3eb8b12f-a4ad-4dc3-bb01-e8bafc401d20",
    "nonce": "d2edbfa2-c1ba-4dd0-a8f7-675388d99a45",
    "code_challenge": "JxJFoH3zpW9hLd_YfXhJZlGxUxFBYGm8UIJyOYhC64k",
    "response_mode": "fragment"
  }
}
```

2. http://localhost:8080/realms/reports-realm/protocol/openid-connect/token

смотрим payload (form data)

```
code_verifier=WdihDEzIuw9LRrSFULBe7fTyWxpBWiArAvG3E2RdJsOcpki4azNY0TzE2e2iwcCYUrSrHeDobb9HF0PgFFG8jauSALeefcQQ
```

проверяем, должно быть так: BASE64URL(SHA256(code_verifier)) == code_challenge

```sh
CODE_VERIFIER="WdihDEzIuw9LRrSFULBe7fTyWxpBWiArAvG3E2RdJsOcpki4azNY0TzE2e2iwcCYUrSrHeDobb9HF0PgFFG8jauSALeefcQQ"

echo -n "$CODE_VERIFIER" \
  | openssl dgst -sha256 -binary \
  | openssl base64 \
  | tr '+/' '-_' \
  | tr -d '='

JxJFoH3zpW9hLd_YfXhJZlGxUxFBYGm8UIJyOYhC64k
```

# Создать архитектуру решения для подготовки и получения отчётов

* [BionicPRO_C4_model.etl.drawio](./task2/BionicPRO_C4_model.etl.drawio)
* [BionicPRO_C4_model.etl.svg](./task2/BionicPRO_C4_model.etl.svg)

# Разработать Airflow DAG и настроить его на запуск по расписанию.

## Запуск Airflow в режиме разработчика

### Подготовка источника и получателя данных

```sh
docker compose -f docker-compose.dev.yml up -d
```

### Запуск etl

```sh
export AIRFLOW_HOME=./task2/etl/airflow_dev
export AIRFLOW_CONN_CRM_POSTGRES=postgresql://airflow:airflow@localhost:5432/crm
export CLICKHOUSE_HOST=localhost

cd task2/etl
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.dev.txt 

airflow standalone
```

Креды админа будут в $AIRFLOW_HOME/simple_auth_manager_passwords.json.generated

## Запуск Airflow в контейнере

1. Задаем переменные окружения в .env

| Переменная                                     | Значение (пример)                                          | Назначение                                                                              |
| ---------------------------------------------- | ---------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **AIRFLOW_UID**                                | `1000`                                                     | UID пользователя внутри контейнера Airflow, чтобы файлы в volume имели правильные права |
| **AIRFLOW_DB_USER**                            | `airflow`                                                  | Имя пользователя для базы данных Airflow (Postgres)                                     |
| **AIRFLOW_DB_PASSWORD**                        | `airflow`                                                  | Пароль пользователя для базы Airflow                                                    |
| **AIRFLOW_DB_NAME**                            | `airflow`                                                  | Имя базы данных Airflow                                                                 |
| **AIRFLOW_ADMIN**                              | `admin`                                                    | Логин администратора Airflow для веб-интерфейса                                         |
| **AIRFLOW_ADMIN_PASSWORD**                     | `admin`                                                    | Пароль администратора Airflow                                                           |
| **CLICKHOUSE_DB**                              | `bionicpro`                                                | Имя базы данных OLAP в ClickHouse                                                       |
| **CLICKHOUSE_USER**                            | `airflow`                                                  | Пользователь ClickHouse для подключения ETL                                             |
| **CLICKHOUSE_PASSWORD**                        | `airflow`                                                  | Пароль пользователя ClickHouse                                                          |
| **CRM_DB_NAME**                                | `crm`                                                      | Имя базы данных CRM (Postgres)                                                          |
| **CRM_DB_USER**                                | `airflow`                                                  | Пользователь для подключения к CRM-базе                                                 |
| **CRM_DB_PASSWORD**                            | `airflow`                                                  | Пароль пользователя для CRM-базы                                                        |
| **AIRFLOW__CORE__EXECUTOR**                    | `CeleryExecutor`                                           | Тип executor в Airflow (параллельное выполнение задач через Celery)                     |
| **AIRFLOW__CORE__AUTH_MANAGER**                | `FabAuthManager`                                           | Менеджер аутентификации Airflow                                                         |
| **AIRFLOW__CORE__DEFAULT_TIMEZONE**            | `Europe/Moscow`                                            | Таймзона Airflow по умолчанию                                                           |
| **AIRFLOW__DATABASE__SQL_ALCHEMY_CONN**        | `postgresql+psycopg2://airflow:airflow@airflow-db/airflow` | Строка подключения к базе Airflow                                                       |
| **AIRFLOW__CELERY__RESULT_BACKEND**            | `db+postgresql://airflow:airflow@airflow-db/airflow`       | Хранилище результатов задач Celery                                                      |
| **AIRFLOW__CELERY__BROKER_URL**                | `redis://:@redis:6379/0`                                   | URL брокера задач Celery (Redis)                                                        |
| **AIRFLOW__CORE__FERNET_KEY**                  | `jsDPRErfv8Z_eVTnGfF8ywd19j4pyqE3NpdUBA_oRTo=`             | Ключ для шифрования переменных и соединений Airflow                                     |
| **AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION** | `true`                                                     | Новый DAG по умолчанию ставится в паузу                                                 |
| **AIRFLOW__CORE__LOAD_EXAMPLES**               | `false`                                                    | Не загружать примеры DAG                                                                |
| **AIRFLOW__CORE__EXECUTION_API_SERVER_URL**    | `http://airflow-apiserver:8080/execution/`                 | URL API Airflow для внешнего взаимодействия                                             |
| **AIRFLOW__SCHEDULER__ENABLE_HEALTH_CHECK**    | `true`                                                     | Включение healthcheck планировщика                                                      |
| **AIRFLOW_CONN_CRM_POSTGRES**                  | `postgresql://airflow:airflow@crm-db:5432/crm`             | Соединение Airflow с CRM-базой (Postgres)                                               |
| **_AIRFLOW_DB_MIGRATE**                        | `true`                                                     | При запуске `airflow-init` выполнить миграции базы                                      |
| **_AIRFLOW_WWW_USER_CREATE**                   | `true`                                                     | Создать веб-пользователя при инициализации Airflow                                      |
| **_AIRFLOW_WWW_USER_USERNAME**                 | `admin`                                                    | Логин веб-пользователя при инициализации                                                |
| **_AIRFLOW_WWW_USER_PASSWORD**                 | `admin`                                                    | Пароль веб-пользователя при инициализации                                               |

2. Запускаем стек

```sh
cd task2/etl
docker compose up -d
```

## Описание ETL-процесса

* **Скрипт:** `bionicpro_reports_dag`
* **Расписание:** `15 * * * *` (каждый час, в 15 минут)
* **Тип загрузки:** инкрементальный
* **Хранилище:** ClickHouse (OLAP)
* **Шаги:**

  1. **`extract_load_crm`**
    * Извлекает данные клиентов из CRM (PostgreSQL)
    * Использует watermark (`CRM_WATERMARK`) для инкрементальной загрузки
    * Загружает данные в ODS-таблицу ClickHouse

  2. **`refresh_user_mart`**
    * Пересчитывает витрину отчётности за скользящее окно дней
    * Агрегирует телеметрию в разрезе:
      * пользователя
      * протеза
      * дня
    * Объединяет телеметрию с данными клиентов из CRM

  3. **`done`**
   * Технический маркер завершения DAG

## Схемы данных в OLAP хранилище

### 1. Данные CRM

```sql
bionicpro.ods_crm_customers
```

**Назначение:**
Оперативное хранилище клиентов из CRM.

**Описание полей:**

| Поле        | Тип      | Описание                            |
| ----------- | -------- | ----------------------------------- |
| customer_id | String   | Идентификатор клиента (бизнес-ключ) |
| full_name   | String   | ФИО клиента                         |
| email       | String   | Email                               |
| country     | String   | Страна                              |
| updated_at  | DateTime | Время обновления записи в CRM       |

### 2. Телеметрия устройств

```sql
bionicpro.raw_telemetry_events
```

**Назначение:**
Хранение «сырых» событий телеметрии от устройств.

**Описание полей:**

| Поле          | Тип      | Описание                 |
| ------------- | -------- | ------------------------ |
| ts            | DateTime | Время события            |
| customer_id   | String   | Идентификатор клиента    |
| prosthesis_id | String   | Идентификатор устройства |
| response_ms   | Float64  | Время отклика            |
| is_error      | UInt8    | Флаг ошибки              |
| battery_level | Float64  | Уровень батареи          |

### 3. Витрина отчётов

```sql
bionicpro.dm_user_daily_telemetry
```

**Назначение:**
Витрина для сервиса отчётов.

**Описание полей:**

| Поле              | Тип      | Описание           |
| ----------------- | -------- | ------------------ |
| event_date        | Date     | Дата               |
| customer_id       | String   | Клиент             |
| prosthesis_id     | String   | Устройство         |
| full_name         | String   | ФИО клиента        |
| country           | String   | Страна             |
| events_cnt        | UInt64   | Количество событий |
| error_events_cnt  | UInt64   | Количество ошибок  |
| avg_response_ms   | Float64  | Средний отклик     |
| p95_response_ms   | Float64  | 95-й перцентиль    |
| avg_battery_level | Float64  | Средний заряд      |
| last_update       | DateTime | Время пересчёта    |

# Создайте бэкенд-часть приложения для API

## Backend API

Директория проекта: `./task2/backend/`

### FastAPI

Приложение инициализируется в `main.py`:

* настраивается CORS
* подключается основной роутер API
* используется централизованная конфигурация через `pydantic-settings`

### Аутентификация

* JWT проверяется через JWKS Keycloak
* Валидируются:

  * подпись
  * срок действия
  * issuer
  * наличие обязательных claim’ов (`sub`, `userid`)
* В результате формируется модель `AuthenticatedUser`

### Основной endpoint

`GET /reports`

* Проверяет роль пользователя (`PROTHETIC_ROLE`)
* Выполняет запрос в `ClickHouse`
* Возвращает агрегированный отчёт:

```json
{
  "customer_id": "c001",
  "full_name": "Alex Ivanov",
  "country": "RU",
  "details": [
    {
      "event_date": "2026-01-17",
      "prosthesis_id": "p1",
      "events": 6,
      "error_events": 2,
      "avg_response_ms": 153.3,
      "p95_response_ms": 190.0,
      "avg_battery_level": 87.5
    }
  ]
}
```


# Реализуйте ограничение доступа к эндпоинту отчётности

В keycloak добавлен бизнес атрибут `userid` (идентификатор пользователя).

```json
  {
    "username": "prothetic3",
    "enabled": true,
    "email": "prothetic3@example.com",
    "firstName": "Prothetic",
    "lastName": "Three",
    "attributes": {
      "userid": ["c003"]
    },        
  }
 ```

 Для клиента `reports-frontend` добавлен `protocolMappers` для включения атрибута с идентификатором пользователя в состав токена.
 ```json
  "protocolMappers": [
  {
      "name": "userid",
      "protocol": "openid-connect",
      "protocolMapper": "oidc-usermodel-attribute-mapper",
      "consentRequired": false,
      "config": {
        "user.attribute": "userid",
        "claim.name": "userid",
        "jsonType.label": "String",
        "access.token.claim": "true",
        "id.token.claim": "false",
        "userinfo.token.claim": "true",
        "multivalued": "false"
      }
    }
  ]
 ```

На стороне бэкенда реализована проверка JWT токена:
  * подпись
  * срок действия
  * наличие обязательных claim’ов (`sub`, `userid`)

Также проекряется, что пользователь включен в роль `"prothetic_user"` 

# Запуск всего стека

В корне проекта создан файл `docker-compose.full.yml`. Он включает в себя сервис авторизации, etl, хранилище данных, backend и frontend.

Запуск:
```sh
docker compose -f docker-compose.full.yml up -d
```

Ресурсы:

* Keycloak: `http://localhost:8080`
* Фронт: `http://localhost:3000`
* Бэк под отчеты: `http://localhost:8000`
* Airflow: `http://localhost:18080`
