# Workout Energy System

เว็บแอปคำนวณ Mechanical Work · Exercise Calories · Nutrition Planner
(Vite + React, ทำงานฝั่ง browser ทั้งหมด ไม่มี backend)

## รันในเครื่องตัวเอง

```bash
npm install
npm run dev
```

## Build สำหรับ production

```bash
npm run build   # ได้ไฟล์ static ในโฟลเดอร์ dist/
npm start       # เสิร์ฟ dist/ ที่พอร์ต $PORT (ค่าเริ่มต้น 3000)
```

## Deploy บน Railway

โปรเจกต์นี้ deploy จาก repo `Ninjaa009/App_1.0` โดยตั้งค่าใน Railway ดังนี้

| ค่า | ที่ต้องตั้ง |
| --- | --- |
| Root Directory | `/workout-energy-system` |
| Build Command | `npm install && npm run build` |
| Start Command | `npx serve -s dist -l $PORT` |

ค่าเหล่านี้ถูกกำหนดไว้แล้วใน `railway.json` ในโฟลเดอร์นี้
