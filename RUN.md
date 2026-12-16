# Запуск практичної №4 (Windows PowerShell)

1. Розпакувати ZIP і відкрити каталог проєкту у VS Code.
2. Виконати:

```powershell
npm.cmd ci
npm.cmd run lint
npm.cmd run docs
Start-Process .\docs\index.html
npm.cmd run mock
```

3. У другому терміналі перевірити:

```powershell
curl.exe -i http://localhost:4010/rooms
curl.exe -i -X POST http://localhost:4010/bookings -H "Authorization: Bearer test" -H "Content-Type: application/json" --data-binary "@booking-ok.json"
curl.exe -i -X POST http://localhost:4010/bookings -H "Authorization: Bearer test" -H "Content-Type: application/json" --data-binary "@booking-invalid.json"
```

Очікувано: без токена 401; створення 201 і Location; некоректне тіло 422 (Prism може повернути інший код згідно з його версією, зафіксуйте фактичний результат).

Зробити скріншоти lint, документації, трьох запитів. Prism перевіряє контракт, а не реальні ролі або збереження бронювань. Після перевірки опублікувати власний репозиторій kss-pr04 і вставити посилання у звіт.
