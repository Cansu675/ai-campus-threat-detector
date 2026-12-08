# Okul Güvenliği İçin Gizlilik Odaklı Erken Tehdit Tespit Sistemi

Bu proje, okul ortamlarında olası silah kaynaklı tehditleri erken fark etmeye yönelik, **kenar yapay zekâ (edge AI) ile çalışan ve gizliliği önceleyen bir prototip** geliştirme önerisidir. Sistem; kamera görüntülerinde silah tespiti, zamansal doğrulama ve yetkili güvenlik personeline uyarı iletimini araştırır.

> **Durum:** Bu depo şu anda araştırma önerisini tanımlayan README dosyasını içeriyor. Aşağıdaki mimari ve hedefler önerilen çalışmayı anlatır; çalışan veya test edilmiş özellikler olarak değerlendirilmemelidir.

## Amaç ve hedefler

- Kamera görüntülerinde ateşli silah ve bıçak gibi tehdit unsurlarını tespit etmek.
- Tek karedeki hatalı algılamaları azaltmak için tespitleri ardışık karelerde doğrulamak.
- Olayın hangi kamera, bina veya katla ilişkili olduğunu gösterecek bir uyarı akışı tasarlamak.
- Görüntüleri mümkün olduğunca yerel ağda işleyerek kişisel verilerin dışarı aktarılmasını önlemek.
- Kontrollü laboratuvar deneyleriyle tespit başarımını ve uyarı gecikmesini değerlendirmek.

## Önerilen sistem akışı

1. Kamera akışından kareler alınır.
2. Kenar cihazında çalışan nesne tespit modeli olası tehditleri belirler.
3. Takip ve zamansal doğrulama adımı, tespitin **3–5 ardışık karede** görülmesini arar. Öneride bu aralık yaklaşık **100–150 ms** olarak ele alınmıştır; gerçek değer kamera kare hızına ve donanıma bağlıdır.
4. Doğrulanan olay; kamera konumu ve olay bilgisiyle güvenlik paneline iletilir.
5. Olay görüntüsü gerekiyorsa yüzler bulanıklaştırılır; rutin görüntülerin saklanmaması hedeflenir.

## Önerilen teknoloji seçenekleri

Araştırma önerisinde aşağıdaki araçlar olası seçenekler olarak yer alır; nihai seçim uygulama ve donanım denemeleriyle yapılmalıdır:

- **Nesne tespiti:** YOLOv8s veya YOLOv11n
- **Model çalıştırma / hızlandırma:** ONNX veya TensorRT FP16
- **Nesne takibi:** ByteTrack
- **Sunucu ve olay iletimi:** FastAPI ve WebSocket
- **Arayüz:** Güvenlik personeli için duyarlı web paneli

## Gizlilik ve güvenli kullanım

- Görüntü analizi yerel cihazda veya kurumun yerel ağında gerçekleştirilmelidir; buluta görüntü aktarımı hedeflenmemektedir.
- Sürekli görüntü arşivlemek yerine rutin karelerin atılması, yalnızca gerekli olay bilgilerinin işlenmesi amaçlanır.
- Olay kaydında kullanılacak görüntülerde yüz bulanıklaştırma uygulanması planlanır.
- Prototip, tek başına güvenlik kararı vermemeli; uyarılar yetkili personel tarafından değerlendirilmelidir.
- Gerçek kişilerin veya öğrencilerin görüntülerini kullanmak yerine, değerlendirmeler kontrollü ve güvenli laboratuvar koşullarında, zararsız maketlerle yapılmalıdır. Bu ilke, projenin **kendi çekeceği** görüntüler (okul kamerası, öğrenciler) için geçerlidir; model eğitiminde kullanılan, halihazırda kamuya açık, üçüncü taraf açık lisanslı veri setlerindeki kişi görüntüleri bu kapsamın dışındadır (bkz. `docs/dataset.md`).

## Değerlendirme planı

Önerilen deneyler, kontrollü üniversite laboratuvarı ortamında güvenli maketler kullanılarak yürütülecektir. Değerlendirmede tespit başarımı, yanlış alarm sayısı, zamansal doğrulamanın etkisi ve uçtan uca uyarı gecikmesi incelenecektir.

Araştırma önerisindeki hedeflerden biri **mAP@0.5 değerinin en az %85 olmasıdır**. Bu, öneri aşamasındaki bir başarı hedefidir; mevcut depoda ölçülmüş bir sonuç değildir. Donanım ve veri koşulları belirtilmeden belirli bir çıkarım veya uyarı gecikmesi sonucu taahhüt edilmemektedir.

## Beklenen çıktı

Çalışmanın sonunda, tehdit tespiti, zamansal doğrulama ve olay bildirimi adımlarını birleştiren; gizlilik önlemleri ve performansı kontrollü deneylerle değerlendirilen bir prototip elde edilmesi amaçlanmaktadır.

## Kaynak belge

Bu README, proje sahibi tarafından sağlanan TÜBİTAK 2209-A araştırma önerisi temel alınarak hazırlanmıştır. README’deki tasarım ve başarı ölçütleri öneri belgesindeki planı yansıtır; uygulama ve deney sonuçları gerçekleştirilmeden doğrulanmış kabul edilmemelidir.
