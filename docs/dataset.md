# Veri seti edinme

Bu projenin gizlilik ilkesi ("gercek ogrenci/kisi goruntusu
kullanilmaz", bkz. README.md "Gizlilik ve guvenli kullanim"), BU
PROJE KAPSAMINDA CEKILECEK goruntuler icin gecerlidir: okuldaki
ogrenci ve kisiler izinsiz kaydedilmez, degerlendirme deneyleri
kontrollu laboratuvar ortaminda zararsiz maketlerle yapilir.

Model egitimi icin kullanilan ucuncu taraf, acik lisansli veri
setlerindeki (internet/haber/gozetim kamerasi kaynakli, halihazirda
kamuya acik) kisi goruntuleri bu kapsamin disindadir; bu goruntuler
projenin kendi cektigi veri degildir ve kullanimlari gizlilik
ilkesini ihlal etmez.

## Secenek 1: ari-dasci/OD-WeaponDetection (onerilen - ilk deneyler icin)

Granada Universitesi DaSCI arastirma grubunun acik, akademik olarak
yaygin kullanilan silah/bicak tespiti veri seti (CC BY 4.0).

- Pistol detection: 3000 goruntu / 3463 etiketli nesne, tek sinif (`pistol`).
- Knife_detection: 2078 goruntu, tek sinif (`knife`).
- Etiket formati: Pascal VOC (XML); proje icin YOLO formatina cevrilir.
- Kaynak: https://github.com/ari-dasci/OD-WeaponDetection

İndirme ve donusturme:

```bash
python scripts/download_ari_dasci_dataset.py
python scripts/prepare_ari_dasci_dataset.py --val-ratio 0.15
```

Ilk komut `data/raw/ari_dasci/` altina sadece gerekli iki klasoru
(git sparse-checkout ile, ~900 MB) indirir. Ikinci komut, XML
etiketlerini `configs/config.yaml`'daki siniflarla hizali YOLO
formatina cevirip `data/processed/ari_dasci/` altina train/val olarak
boler ve bir `dataset.yaml` uretir (sinif eslemesi: `pistol` ->
`firearm`, `knife` -> `knife`).

Kullanirken CC BY 4.0 geregi veri setine atif yapin (bkz.
`data/raw/ari_dasci/License.md`).

## Ek: hhh134/YOLO-DeskDataset (hard-negative / yanlis pozitif azaltma)

Ilk egitimde (bkz. `docs/evaluation.md`) model, elde tutulan kalem gibi
uzun/ince nesneleri silah olarak yanlis tespit etti. Bunu azaltmak
icin HuggingFace'teki masa-ustu nesne veri seti (kalem, cetvel, makas,
kalemlik, vb. 80 sinif - hicbiri silah degil, CC BY 4.0) kullanildi.

Bu veri setindeki kendi 80 sinif etiketi KULLANILMAZ: her goruntu
`scripts/prepare_desk_dataset.py` ile BOS bir etiketle ("burada
firearm/knife yok") `data/processed/ari_dasci/` egitim setine
hard-negative olarak eklenir; amaci yeni bir sinif eklemek degil,
modele "uzun/ince elde tutulan nesne her zaman silah degildir"
ogretmektir.

- Kaynak: https://huggingface.co/datasets/hhh134/YOLO-DeskDataset (CC BY 4.0)
- Augmente edilmis kopyalar (`_aug` iceren dosya adlari) atlanir;
  sadece ~567 ozgun goruntu kullanilir.

```bash
python scripts/download_desk_dataset.py
python scripts/prepare_desk_dataset.py
```

Kullanirken CC BY 4.0 geregi veri setine atif yapin.

## Secenek 2: Roboflow Universe

1. https://universe.roboflow.com adresinde "weapon detection" veya
   "knife detection" arayip acik lisansli (CC BY 4.0 vb.) bir proje sec.
2. Proje sayfasinda "Download Dataset" > "show download code" ile
   `workspace`, `project` ve `version` degerlerini al.
3. Kendi Roboflow hesabindan bir API anahtari olustur.
4. Ortam degiskenini ayarla (bu anahtar repoya YAZILMAZ):

   ```powershell
   $env:ROBOFLOW_API_KEY = "senin-api-anahtarin"
   ```

5. Indir:

   ```bash
   python scripts/download_dataset.py --workspace <workspace> --project <project> --version <N>
   ```

   Veri seti `data/raw/` altina iner (bu klasor .gitignore ile
   versiyon kontrolune dahil edilmez).

## Secenek 3: Manuel indirme

Herhangi bir acik lisansli veri setini elle indirip `data/raw/` altina
cikartabilirsin. Script'e ihtiyac yoktur; onemli olan veri setinin
lisansina uyulmasi ve bir arastirma/okul kamerasindan ozel izin
olmadan toplanmis goruntu icermemesidir.

## Dikkat

- Indirilen her veri setinin lisansini kontrol et, gerektiginde atif yap.
- Bu proje kapsaminda okuldaki ogrenci/kisilerin ozel olarak,
  izinsiz kaydedilmis goruntuleri KULLANILMAZ; degerlendirme
  deneyleri kontrollu laboratuvar ortaminda maketlerle yapilir.
- Ucuncu taraf, acik lisansli egitim veri setlerindeki (bu belgede
  listelenenler gibi) kisi goruntuleri bu kisitlamanin disindadir.
