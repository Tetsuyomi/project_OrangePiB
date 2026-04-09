# OrangePi Tomato Sorter MVP

Полный MVP для диплома:
- детекция каждого помидора (`bbox + class + confidence`);
- оценка расстояния до цели по ширине bbox;
- сортировка шаговым двигателем через `gpio` CLI (`continuous_rotation.py`-подход);
- тюнинг параметров двигателя и тесты.

## Структура

- `config.yaml` — единая конфигурация камеры, модели, мотора и дистанции.
- `models/best_int8.tflite` — основная детекторная модель.
- `models/model.tflite` — классификатор (для сравнения/legacy).
- `tomato_sorter/` — ядро проекта (config, runtime, motor, distance, tuning).
- `scripts/` — исполняемые сценарии.
- `tests/` — unit + mock integration тесты.
- `outputs/` — артефакты запусков и тюнинга.

## Установка на чистую Ubuntu 22.04 (OrangePi)

### 1) Система

```bash
sudo apt update
sudo apt -y upgrade
sudo apt -y autoremove
sudo apt install -y \
  git curl wget ca-certificates \
  python3 python3-pip python3-venv python3-dev \
  build-essential pkg-config cmake \
  libgl1 libglib2.0-0 libjpeg-dev zlib1g-dev \
  v4l-utils ffmpeg
```

### 2) Установка `gpio` CLI (wiringOP)

```bash
cd ~
git clone https://github.com/orangepi-xunlong/wiringOP.git
cd wiringOP
chmod +x build
sudo ./build clean
sudo ./build
gpio -v
gpio readall
```

### 3) Python окружение

```bash
git clone <YOUR_REPO_URL> orangepi_tomato_repo
cd orangepi_tomato_repo
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

## Конфиг

Редактируйте `config.yaml`:
- `camera.max_index`, `camera.backend`
- `model.conf`, `model.iou`, `model.imgsz`
- `motor.dir_pin`, `motor.pul_pin`, `motor.steps_per_action`, `motor.pulse_delay_ms`
- `motor.decision_streak`, `motor.cooldown_sec`
- `distance.focal_length_px`, `distance.tomato_diameter_cm`

## Запуск

### 1) Сравнение двух моделей на изображениях

Положите изображения в `data/tomato/`:

```bash
python scripts/compare_models_on_images.py
```

Выход:
- `outputs/compare_best_int8_tflite/` (bbox)
- `outputs/compare_model_tflite/` (классификация кадра)

### 2) Детекция + расстояние (без двигателя)

```bash
python scripts/camera_detect_and_distance.py
```

### 3) Диагностика двигателя

```bash
python scripts/motor_diagnostics.py
```

### 4) Детекция + сортировка мотором

```bash
python scripts/camera_detect_and_sort.py
```

Логика решения:
- берётся наиболее уверенный bbox;
- класс `0` -> CW, класс `1` -> CCW;
- мотор срабатывает после `motor.decision_streak` одинаковых решений подряд;
- между срабатываниями выдерживается `motor.cooldown_sec`.

### 5) Тюнинг параметров мотора

```bash
python scripts/tune_motor_config.py
```

Отчёт:
- `outputs/tuning_report.json`

Рекомендуемое правило выбора:
- для диплома использовать баланс скорости/стабильности (минимальная длительность цикла без ошибок).

## Тесты

Локальные авто-тесты:

```bash
pytest -q
```

Покрывают:
- валидацию конфигурации;
- расчёт расстояния;
- decision logic (streak/cooldown);
- mock-интеграцию motor backend без реального GPIO.

## Важные примечания

- Для bbox по каждому томату используйте только `best_int8.tflite`.
- `model.tflite` не подходит для multi-object bbox, это классификатор кадра.
- Перед полевым запуском обязательно проверьте pin map под вашу конкретную плату OrangePi (`gpio readall`), так как в backup встречались разные комментарии к физическим пинам.
