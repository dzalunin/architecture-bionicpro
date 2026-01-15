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