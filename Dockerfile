# استخدم Python
FROM python:3.11-slim

# اضبط المسار
WORKDIR /app

# نسخ الملفات المطلوبة
COPY backend/requirements.txt .

# تثبيت المتطلبات
RUN pip install --no-cache-dir -r requirements.txt

# نسخ الكود
COPY backend/ .

# تشغيل السيرفر
CMD ["python", "server.py"]
