# Перевод описаний гостиниц: английский → русский

Учебный проект по дообучению модели машинного перевода на параллельных англо-русских описаниях гостиниц.

## Модель

Используется [Helsinki-NLP/opus-mt-en-ru](https://huggingface.co/Helsinki-NLP/opus-mt-en-ru) — предварительно обученная модель MarianMT для перевода с английского на русский. Модель дообучается на парах из `data.txt`; обучение с нуля не проводится.

## Структура проекта

- `hotel_translation.ipynb` — основной Jupyter Notebook: подготовка данных, анализ, разделение выборок, базовая оценка, fine-tuning, BLEU/chrF и MLflow.
- `data.txt` — исходные пары предложений, разделённые табуляцией.
- `requirements.txt` — зависимости для обучения, JupyterLab и веб-приложения.
- `app/` — FastAPI-приложение и HTML-интерфейс переводчика.
- `Dockerfile` — сборка контейнера приложения.

Обученная модель, чекпоинты, база MLflow и результаты экспериментов сохраняются локально и не добавляются в Git:
- `models/final/` — итоговая модель и токенизатор;
- `outputs/checkpoints/` — промежуточные чекпоинты;
- `outputs/` — история обучения, примеры переводов и результаты оценки;
- `mlflow.db` — база экспериментов MLflow.

## 1. Установка Python

Рекомендуется **Python 3.12**. Для Windows установите 64-разрядный Python с официального сайта: https://www.python.org/downloads/windows/

После установки откройте PowerShell и проверьте:

```powershell
py -3.12 --version
```

Python 3.12 выбран для воспроизводимого окружения и совместимости с PyTorch на Windows.

## 2. Получение проекта

Если репозиторий ещё не скачан:

```powershell
git clone -b feature/hotel-translation https://github.com/Akimov52/Machine_Learning.git
cd Machine_Learning
```

Если репозиторий уже есть на компьютере, перейдите в его папку и обновите рабочую ветку:

```powershell
git switch feature/hotel-translation
git pull origin feature/hotel-translation
```

## 3. Создание виртуального окружения

В PowerShell, находясь в корне репозитория:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

## 4. Установка PyTorch с CUDA

Для Windows и NVIDIA GPU установите CUDA-сборку PyTorch отдельно из официального индекса PyTorch:

```powershell
python -m pip install torch --index-url https://download.pytorch.org/whl/cu132
```

В этой команде `cu132` означает сборку PyTorch с CUDA 13.2. Не устанавливайте CPU-сборку PyTorch из обычного PyPI. Если вы хотите работать только на CPU, используйте команду с индексом `https://download.pytorch.org/whl/cpu`.

Для CUDA 13.x нужен достаточно новый драйвер NVIDIA (для CUDA 13.2 — ветка драйверов 580 или новее). Проверьте драйвер командой `nvidia-smi`. Установка CUDA Toolkit сама по себе не устанавливает актуальный драйвер видеокарты.

Если PowerShell запрещает запуск скрипта активации, разрешите его только для текущего окна терминала:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 5. Установка библиотек

```powershell
python -m pip install -r requirements.txt
```

Файл `requirements.txt` намеренно не устанавливает PyTorch: его нужно установить отдельной командой выше, чтобы pip не заменил CUDA-сборку CPU-сборкой.

Проверьте, видит ли PyTorch видеокарту:

```powershell
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA:', torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'GPU не используется')"
```

Если CUDA недоступна, проект сможет работать на CPU, но дообучение будет значительно медленнее. Для практического обучения рекомендуется NVIDIA GPU.

## 6. Запуск JupyterLab

Из корня репозитория и с активированным виртуальным окружением выполните:

```powershell
python -m jupyterlab hotel_translation.ipynb
```

Откроется JupyterLab в браузере. Откройте `hotel_translation.ipynb` и выберите kernel из окружения проекта (обычно `Python 3 (ipykernel)`).

Запускайте ячейки сверху вниз. При первом запуске Transformers скачает исходную модель с Hugging Face. Ноутбук прочитает пары из `data.txt`, удалит повторяющиеся исходные предложения, разделит данные на обучающую, валидационную и тестовую выборки, сравнит исходную модель с дообученной и сохранит результаты.

Настройки batch size автоматически выбираются по объёму доступной видеопамяти. При малом объёме VRAM используется batch size 1, накопление градиента и gradient checkpointing. Для CPU обучение также возможно, но может быть очень долгим.

По умолчанию BLEU и chrF рассчитываются на подмножестве до 512 тестовых примеров. В конце ноутбука есть необязательная ячейка полной оценки на всей тестовой выборке: установите в ней `RUN_FULL_TEST_EVALUATION = True`, чтобы выполнить полный проход.

## 7. Просмотр экспериментов в MLflow

После выполнения ноутбука в корне репозитория появится `mlflow.db`. При активном виртуальном окружении запустите в отдельном терминале:

```powershell
.\.venv\Scripts\Activate.ps1
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Откройте http://127.0.0.1:5000 и выберите эксперимент `hotel-translation`. Остановить сервер можно сочетанием `Ctrl+C`.

## 8. Запуск веб-приложения

После обучения модель и токенизатор будут находиться в `models/final/`. Из корня репозитория и с активным виртуальным окружением запустите:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Откройте http://127.0.0.1:8000. Если `models/final/` существует, приложение загрузит дообученную модель. Если модель ещё не обучена, приложение загрузит исходную модель с Hugging Face.

Проверить состояние API можно по адресу http://127.0.0.1:8000/health. Остановить сервер можно сочетанием `Ctrl+C`.

## 9. Сборка и запуск Docker

Docker необязателен для обучения и запуска Jupyter Notebook. Он нужен для отдельного запуска готового веб-приложения.

Из корня репозитория:

```powershell
docker build -t hotel-translation .
docker run --rm -p 8000:8000 -v "${PWD}/models/final:/models/final:ro" hotel-translation
```

Откройте http://127.0.0.1:8000. Контейнер использует модель из локальной папки `models/final/`, подключённой только для чтения.

## Метрики

- **BLEU** — оценивает совпадение n-грамм перевода с эталонным текстом.
- **chrF** — сравнивает символьные n-граммы и полезна для языков с богатой морфологией.

Высокая метрика не гарантирует идеального перевода. Для итогового отчёта следует также проверить несколько примеров вручную и указать реальные результаты локального запуска.
