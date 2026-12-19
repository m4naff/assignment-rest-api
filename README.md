# Kitab kataloqu · REST API

FastAPI ilə qurulmuş kitab kataloqu kitabın adını və müəllifini SQLite bazasında saxlayır. Server hər kitaba unikal ID verir.

## İşə salmaq

Python 3.11+ və SQLite 3.35+ tələb olunur. Layihə qovluğunda aşağıdakı əmrləri icra edin.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Windows PowerShell-də aktivləşdirmə əmri `.venv\Scripts\Activate.ps1` olur. İlk açılışda `books.sqlite3` yaranır.

[Swagger UI](http://127.0.0.1:8000/docs) səhifəsində **POST /books → Try it out → Execute** seçin. Cavabdakı `id` ilə digər sorğuları yoxlayın. [OpenAPI sxemi](http://127.0.0.1:8000/openapi.json)

| Sorğu | Əməliyyat | Uğurlu cavab |
|---|---|---|
| POST /books | Kitab əlavə edir | 201 və Location başlığı |
| GET /books?limit=20&offset=0 | ID sırası ilə kitabları göstərir | 200 |
| GET /books/{book_id} | Bir kitabı göstərir | 200 |
| PUT /books/{book_id} | Adı və müəllifi birlikdə yeniləyir | 200 |
| DELETE /books/{book_id} | Kitabı silir | 204, boş cavab |

## Nümunə

```bash
curl -i -X POST http://127.0.0.1:8000/books \
  -H 'Content-Type: application/json' \
  -d '{"title":"Dəli Kür","author":"İsmayıl Şıxlı"}'
```

Boş bazaya ilk əlavə zamanı cavab aşağıdakı kimi olur.

```json
{"title":"Dəli Kür","author":"İsmayıl Şıxlı","id":1}
```

Mövcud olmayan kitab üçün 404, boş ad, boş müəllif və ya səhv parametr üçün 422 qaytarılır. Səhifə ölçüsü 1–100 aralığındadır.

## Testlər

`python -m unittest -v` əmri müvəqqəti bazalarda beş test işlədir. Əsas kataloq dəyişmir.
