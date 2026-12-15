<p align="center">
  <img src="./docs/readme-banner.svg" width="100%" alt="Veteriner Kliniği — BSM 311 Web Programlama projesi" />
</p>

<h1 align="center">Veteriner Kliniği Yönetim Sistemi</h1>

**Öğrenci** · Ali Selman Erkan · Öğrenci numarası ve ders grubu teyit bekliyor

**Ders** · BSM 311 Web Programlama

**GitHub** · [aliselman24/veterinary-clinic-management](https://github.com/aliselman24/veterinary-clinic-management)

<p align="center">Klinik operasyonları ve evcil hayvan kayıtları için geliştirilen Türkçe ASP.NET Core MVC uygulaması.</p>

<p align="center">
  <img src="https://img.shields.io/badge/.NET-10-512BD4?style=flat-square&amp;logo=dotnet&amp;logoColor=white" alt=".NET 10" />
  <img src="https://img.shields.io/badge/ASP.NET_Core-MVC-17365D?style=flat-square" alt="ASP.NET Core MVC" />
  <img src="https://img.shields.io/badge/EF_Core-10-512BD4?style=flat-square" alt="Entity Framework Core 10" />
  <img src="https://img.shields.io/badge/SQLite-Database-0F766E?style=flat-square&amp;logo=sqlite&amp;logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Bootstrap-5.3.3-7952B3?style=flat-square&amp;logo=bootstrap&amp;logoColor=white" alt="Bootstrap 5.3.3" />
  <img src="https://img.shields.io/badge/Lisans-MIT-0F766E?style=flat-square" alt="MIT Lisansı" />
</p>

<p align="center">
  <a href="#moduller">Modüller</a> ·
  <a href="#mimari">Mimari</a> ·
  <a href="#is-akislari">İş akışları</a> ·
  <a href="#veri-modeli">Veri modeli</a> ·
  <a href="#kurulum">Kurulum</a> ·
  <a href="#guvenlik">Güvenlik</a> ·
  <a href="#test">Test</a> ·
  <a href="#demo">Demo</a> ·
  <a href="#arayuz">Arayüz</a> ·
  <a href="#depo">Depo</a>
</p>

---

BSM 311 Web Programlama dersi kapsamında geliştirilen bu projede yönetici, klinik bilgilerini ve hekim müsaitliğini yönetir. Üyeler giriş yaparak kendi evcil hayvan kayıtlarını oluşturur ve günceller.

<a name="moduller"></a>

## 🐾 Modüller

| Modül | Mevcut işlev | Kaynak |
| --- | --- | --- |
| 📊 Yönetim paneli | Klinik, hizmet, uzmanlık, hekim, evcil hayvan ve aşı sayaçları ile rol ve randevu durumu dağılımı | [Dashboard](Areas/Admin/Views/Dashboard/Index.cshtml) |
| 🏥 Klinik ve çalışma saatleri | Klinik bilgileri ve haftalık çalışma saatlerinin yönetimi. Aynı gün içindeki çakışan çalışma saatleri reddedilir. | [Klinik servisi](Services/ClinicManagementService.cs) |
| 🧾 Hizmet ve uzmanlık | Kliniğe bağlı hizmetlerin süre ve ücret bilgileri ile uzmanlık kategorilerinin yönetimi | [Hizmet ekranları](Areas/Admin/Views/Services) · [Uzmanlık ekranları](Areas/Admin/Views/Specialties) |
| 🩺 Hekim ve müsaitlik | Hekim profili ve giriş hesabı oluşturma, uzmanlık ve hizmet eşleştirme, tarih bazlı müsaitlik yönetimi | [Hekim servisi](Services/VeterinarianManagementService.cs) |
| 🐕 Evcil hayvan kayıtları | Üyeler kendi kayıtlarını listeler, ekler, düzenler ve siler. Bağlı randevu veya aşı kaydı varsa silme engellenir. | [Üye servisi](Services/PetManagementService.cs) |
| 📅 Randevu yönetimi | Üye talebi, hizmet süresine göre uygun saat, çakışma denetimi, onay/red ve tamamlama | [Randevu servisi](Services/AppointmentService.cs) |
| 💉 Aşı ve muayene | Yetkili hekim tarafından aşı CRUD ve tamamlanan randevuya muayene notu; üyenin kendi kayıtlarını izlemesi | [Aşı servisi](Services/VaccinationService.cs) |
| 🔐 Hesap ve roller | Üye kaydı, e-posta doğrulaması, oturum açma ve role göre erişim | [Identity sayfaları](Areas/Identity/Pages/Account) |

| Rol | Uygulamadaki erişim |
| --- | --- |
| `Admin` | Yönetim paneli; klinik, çalışma saati, hizmet, uzmanlık, hekim, müsaitlik ve randevu yönetimi |
| `Veteriner` | Kendi randevularını görüntüleme, onaylama, reddetme, tamamlama; yetkili olduğu hayvanların aşı kayıtları ve muayene notları |
| `Üye` | Kendi evcil hayvanları, randevuları, aşı takvimi, üye REST API uçları ve MCP erişimi |

Üye randevu talebi oluşturabilir ve bekleyen randevularını düzenleyebilir veya silebilir. Admin ve ilgili hekim onay/red işlemlerini yapabilir. Hekim tamamlanan randevuya muayene notu ekleyebilir ve yetkili olduğu hayvanların aşı kayıtlarını yönetebilir.

<a name="mimari"></a>

## 🏗️ Mimari

MVC controller’ları, modül servisleri üzerinden SQLite’a erişir ve Razor View’ları döndürür. Kayıt ve giriş için ASP.NET Core Identity, Razor Pages kullanır. [Uygulama yapılandırması](Program.cs)

```mermaid
flowchart TD
    Browser["Tarayıcı"]
    Browser --> MVC["ASP.NET Core MVC<br/>Genel, üye ve Admin controller’ları"]
    Browser --> Account["Razor Pages<br/>Kayıt ve giriş"]
    Account --> Identity["ASP.NET Core Identity"]
    Identity -->|"Rol denetimi"| MVC
    MVC --> Views["Razor Views + Bootstrap"]
    Views -->|"HTML yanıtı"| Browser
    MVC --> Services["Uygulama servisleri<br/>Klinik, hekim, evcil hayvan, dashboard"]
    Services --> Context["EF Core · ApplicationDbContext"]
    Identity --> Context
    Context --> Database[("SQLite · app.db")]

    classDef entry fill:#0F766E,color:#FFFFFF,stroke:#0F766E
    classDef data fill:#17365D,color:#FFFFFF,stroke:#365A81
    class Browser,Views entry
    class Context,Database data
```

<a name="is-akislari"></a>

## 🔀 İş Akışları

### Admin · Hekim müsaitliği ekleme

```mermaid
flowchart TD
    Start["Admin · Hekim detayı"] --> Form["Tarih, başlangıç ve bitiş saatini gir"]
    Form --> Check{"Saat sırası geçerli ve aralık<br/>kliniğin çalışma saatleri içinde mi?"}
    Check -->|"Hayır"| Error["Formda doğrulama hatası göster"]
    Check -->|"Evet"| Overlap{"Hekimin aynı gününde<br/>çakışan müsaitlik var mı?"}
    Overlap -->|"Evet"| Error
    Overlap -->|"Hayır"| Save["Müsaitliği kaydet"]
    Save --> Detail["Hekim detayına dön"]
    classDef success fill:#0F766E,color:#FFFFFF,stroke:#0F766E
    class Save,Detail success
```

### Üye · Evcil hayvan kaydı

```mermaid
flowchart TD
    Register["Üye kaydı oluştur"] --> Confirm["E-posta adresini doğrula"]
    Confirm --> Login["Giriş yap"]
    Login --> Pets["Evcil Hayvanlarım"]
    Pets --> Add["Ad, tür, ırk, doğum tarihi ve kilo gir"]
    Add --> Validate{"Form geçerli mi?"}
    Validate -->|"Hayır"| Add
    Validate -->|"Evet"| Save["Kaydı oturumdaki üyeye bağla"]
    Save --> Detail["Kayıt detayını göster"]
    classDef success fill:#0F766E,color:#FFFFFF,stroke:#0F766E
    class Pets,Detail success
```

<a name="veri-modeli"></a>

## 🗄️ Veri Modeli

Şema, klinik ve Identity tablolarının temel ilişkilerini ve seçili alanlarını gösterir. `VeterinarianService` hekimi kendi kliniğindeki hizmete bağlar. `Appointment`, bu eşleşmeyi bileşik foreign key olarak kullanır. [EF Core eşlemeleri](Data/ApplicationDbContext.cs) · [Migration dosyaları](Data/Migrations)

```mermaid
erDiagram
    Clinic ||..o{ ClinicWorkingHour : "çalışma saati"
    Clinic ||..o{ ClinicService : "hizmet"
    Clinic ||..o{ Veterinarian : "hekim"
    AspNetUsers ||..o| Veterinarian : "hekim hesabı"
    AspNetUsers ||..o{ Pet : "sahiplik"
    Veterinarian ||..o{ VeterinarianAvailability : "müsaitlik"
    Veterinarian ||--o{ VeterinarianSpecialties : "uzmanlık eşleşmesi"
    Specialty ||--o{ VeterinarianSpecialties : "hekim eşleşmesi"
    Veterinarian ||--o{ VeterinarianService : "hizmet eşleşmesi"
    ClinicService ||--o{ VeterinarianService : "hekim eşleşmesi"
    Pet ||..o{ VaccinationRecord : "aşı kaydı"
    Pet ||..o{ Appointment : "randevu"
    VeterinarianService ||..o{ Appointment : "hekim ve hizmet"
    Appointment ||--o| ExaminationNote : "muayene notu"

    Clinic {
        int Id PK
        string Name
    }
    ClinicWorkingHour {
        int Id PK
        int ClinicId FK
        int DayOfWeek
        time OpensAt
        time ClosesAt
    }
    ClinicService {
        int Id PK
        int ClinicId FK
        int DurationMinutes
        decimal Fee
    }
    AspNetUsers {
        string Id PK
    }
    Veterinarian {
        int Id PK
        int ClinicId FK
        string UserId FK
    }
    Specialty {
        int Id PK
        string Name
    }
    VeterinarianSpecialties {
        int SpecialtiesId PK, FK
        int VeterinariansId PK, FK
    }
    VeterinarianService {
        int VeterinarianId PK, FK
        int ClinicServiceId PK, FK
        int ClinicId FK
    }
    VeterinarianAvailability {
        int Id PK
        int VeterinarianId FK
        date Date
        time StartsAt
        time EndsAt
    }
    Pet {
        int Id PK
        string OwnerId FK
        string Name
    }
    VaccinationRecord {
        int Id PK
        int PetId FK
        date AdministeredOn
        date NextDoseOn
    }
    Appointment {
        int Id PK
        int PetId FK
        int VeterinarianId FK
        int ClinicServiceId FK
        datetime StartsAtUtc
        int Status
    }
    ExaminationNote {
        int AppointmentId PK, FK
        datetime RecordedAtUtc
    }
```

<a name="kurulum"></a>

## 🚀 Kurulum

**Gereksinimler** · Git ve [.NET 10 SDK](https://dotnet.microsoft.com/download/dotnet/10.0). ASP.NET Core çalışma zamanı en az 10.0.16 olmalıdır. EF Core migration’ları SQLite dosyasını oluşturur.

### 1. Depoyu al ve veritabanını oluştur

```sh
git clone https://github.com/aliselman24/veterinary-clinic-management.git VeterinerKlinigi
cd VeterinerKlinigi
dotnet restore
dotnet tool install --global dotnet-ef --version 10.0.16
dotnet ef database update
```

Makinede `dotnet-ef` 10.0.x zaten kuruluysa kurulum satırını atla. Varsayılan bağlantı `app.db` dosyasını kullanır. [Bağlantı ayarı](appsettings.json) · [EF Core CLI](https://learn.microsoft.com/en-us/ef/core/cli/dotnet)

### 2. İsteğe bağlı · Yerel Admin hesabı

Yönetim panelini denemek için aşağıdaki komutları PowerShell’de proje kökünde çalıştır. Yeni demo Admin adresi `ogrencinumarasi@sakarya.edu.tr` biçiminde olmalıdır. Ders demosu için şartnamede belirtilen parolayı gir. Seeder `Development` ortamında çalışır ve daha önce oluşturulan Admin hesaplarını korur. [Admin seeder](Data/DevelopmentAdminSeeder.cs) · [User Secrets](https://learn.microsoft.com/en-us/aspnet/core/security/app-secrets?view=aspnetcore-10.0)

```powershell
dotnet user-secrets set 'DemoAdmin:Email' (Read-Host 'Öğrenci numarası@sakarya.edu.tr')
$adminPassword = Read-Host 'Yerel admin parolası' -AsSecureString
try {
    $adminCredential = [System.Net.NetworkCredential]::new('', $adminPassword)
    dotnet user-secrets set 'DemoAdmin:Password' $adminCredential.Password
} finally {
    Remove-Variable -Name adminPassword, adminCredential -ErrorAction SilentlyContinue
}
```

### 3. Uygulamayı çalıştır

```sh
dotnet dev-certs https --trust
dotnet run --launch-profile https
```

[Ana sayfayı aç](https://localhost:7277) · [Yönetim panelini aç](https://localhost:7277/Admin/Dashboard) · [Launch profilleri](Properties/launchSettings.json)

Üye olarak denemek için **Hesap oluştur** seçeneğini kullan. `Development` ortamında e-posta doğrulama bağlantısı kayıt onay ekranında görünür. Doğrulamadan sonra giriş yapıp **Evcil Hayvanlarım** sayfasını aç.

## REST API

| Üye ucu | İşlev |
| --- | --- |
| `GET /api/member/available-slots?serviceId=1&date=2026-12-11&veterinarianId=1` | Hizmet, tarih ve isteğe bağlı hekim filtreleriyle uygun saatleri döndürür. Randevu formu bu ucu çağırır. |
| `GET /api/member/pets/1/vaccinations` | Üyenin kendi evcil hayvanının aşı DTO listesini döndürür. |

İstekler üye oturumuyla yapılır. Başarılı liste `200`, geçersiz parametre `400`, anonim istek `401`, yanlış rol `403` ve erişilemeyen kayıt `404` döndürür. Düzenleme sırasında `excludeAppointmentId` ile seçilen randevu bekleme durumunda değilse `409` döner. Örnekteki kimlikler ve tarih temsilidir; gerçek sorguda mevcut hizmeti ve gelecekte müsaitlik tanımlanmış bir günü kullanın. Örnek uygun saat yanıtı:

```json
[
  {
    "veterinarianId": 1,
    "veterinarianName": "Demo Hekim",
    "clinicId": 1,
    "clinicName": "Demo Klinik",
    "date": "2026-12-11",
    "startsAt": "09:00:00",
    "endsAt": "09:30:00"
  }
]
```

## MCP

| Araç | Argümanlar | İşlev |
| --- | --- | --- |
| `uygun_saatler` | `hizmetId, tarih` | O günün rezervasyona açık saatlerini listeler. |
| `asi_takvimi` | `hayvanAdi` | Üyenin kendi hayvanının geçmiş aşılarını ve yaklaşan dozlarını listeler. |
| `randevu_olustur` | `hayvanId, hekimId, hizmetId, tarih, saat` | Üyenin kendi hayvanı için bekleyen randevu kaydeder. |

Üye olarak giriş yap ve **MCP Erişimi** ekranından bir token oluştur. MCP Inspector’da **Streamable HTTP**, `https://localhost:7277/mcp` ve `Authorization: Bearer <accessToken>` başlığı ile bağlan. Token 20 dakika geçerlidir. Tarih biçimi `yyyy-MM-dd`, saat biçimi `HH:mm`. MVC, API ve MCP aynı servisleri kullanır.

![MCP Inspector CLI ile gerçek asi_takvimi çağrısının kayıtlı çıktısı](docs/evidence/mcp-inspector-cli.png)

<a name="guvenlik"></a>

## Güvenlik

| Kontrol | Uygulama |
| --- | --- |
| Kimlik doğrulama | ASP.NET Core Identity, benzersiz e-posta, onaylı hesap zorunluluğu ve parola hash'leme; [Program.cs](Program.cs) |
| Rol ve kayıt sahipliği | Admin, Veteriner ve Üye rolleri sunucuda denetlenir. Üye yalnızca kendi hayvanlarına erişebilir; hekim randevu ve sağlık kayıtlarında yetkisiyle sınırlıdır. |
| CSRF | MVC değişiklik formlarında ve MCP token oluşturma isteğinde antiforgery doğrulaması uygulanır. |
| REST | Üye rolü zorunludur, parametreler doğrulanır, erişilemeyen kayıtlar 404 ile gizlenir ve yanıtlar önbelleğe alınmaz. [API controller](Controllers/MemberApiController.cs) |
| MCP | Ayrı bearer authentication şeması, Üye rolü ve 20 dakikalık token süresi uygulanır; cookie tek başına MCP erişimi sağlamaz. [Token controller](Controllers/IntegrationController.cs) |
| Yerel veriler | Demo Admin yalnız Development ortamında yapılandırılır; parola User Secrets veya ortam değişkenlerinden alınır. SQLite dosyaları ve yan dosyaları Git dışında tutulur. [Seeder](Data/DevelopmentAdminSeeder.cs) · [.gitignore](.gitignore) |

Development ortamında e-posta doğrulama bağlantısı demo amacıyla gösterilir; bu, üretim e-posta teslimatının doğrulandığı anlamına gelmez. Gerçek parola, token ve kişisel kayıtları ekran görüntülerine veya depoya eklemeyin.

## Test

[Uçtan uca test](docs/smoke.py), ayrılmış bir SQLite veritabanında test kayıtları oluşturur. Windows PowerShell’de boş bir veritabanına bağlantıyı ve demo Admin ortam değişkenlerini ayarla, migration’ları uygula ve uygulamayı Development modunda başlat. Aynı demo Admin değişkenleriyle `python docs/smoke.py http://127.0.0.1:5294` komutunu çalıştır.

[GitHub Actions: Build and smoke tests](https://github.com/aliselman24/veterinary-clinic-management/actions/workflows/smoke.yml) her main push ve pull request için Release derlemesi, geçici SQLite migration'ları ve uçtan uca testleri çalıştırır. CI yalnızca yerel test hesabı ve çalışma zamanında üretilen parola kullanır; gerçek veritabanını veya kişisel kimlik bilgilerini kullanmaz. Son çalışma sonucu Actions ekranından doğrulanır.

10 Aralık 2026 doğrulamasında üç migration boş bir SQLite veritabanına uygulandı. Windows x64 bağımsız .NET 10.0.16 yayınıyla üç rol, altı temel varlıkta CRUD, süre çakışması, eşzamanlı rezervasyon, onay/red, muayene notu, kayıt sahipliği, REST durum kodları ve üç MCP aracı test edildi. Edge’de randevu formu 360, 390, 768 ve 1280 px genişliklerde kontrol edildi.

### 14 Aralık 2026 doğrulama özeti

[GitHub Actions #2](https://github.com/aliselman24/veterinary-clinic-management/actions/runs/49325709054) · [Test edilen commit](https://github.com/aliselman24/veterinary-clinic-management/commit/bef8ed23b23d29d77b71f966f2f2f68397164355)

| Kontrol | Sonuç |
| --- | --- |
| Release build | Başarılı; 0 uyarı, 0 hata |
| Boş SQLite veritabanı | 3 migration başarılı |
| Admin giriş ve temel kayıt oluşturma | PASS |
| Klinik çalışma saati / hekim müsaitliği çakışması ve mesai sınırı | PASS |
| 15 dakikalık slot adımı, son saat, boş takvim ve Admin rolü | PASS |
| REST durum kodları ve Razor entegrasyonu | PASS |
| MCP bearer, geçersiz token, rol ve CSRF | PASS |
| Geçmiş tarih, müsait olmayan gün, mesai dışı saat ve gün sonu | PASS |
| Reddedilen saat yeniden açılır, bağlı randevusu olan hayvan korunur | PASS |
| Üç MCP aracı, randevu oluşturma ve süre çakışması | PASS |
| Eşzamanlı rezervasyon, randevu düzenleme/silme ve Admin reddi | PASS |
| Tamamlanan randevunun üye tarafından değiştirilememesi | PASS |
| Hekim onayı, tamamlama, muayene notu ve aşı CRUD | PASS |
| İkinci üye için MVC, REST ve MCP sahiplik denetimi | PASS |
| Evcil hayvan CRUD | PASS |
| Klinik, hizmet ve hekim CRUD | PASS |

Sonuç: 14/14 smoke test grubu başarıyla tamamlandı. Bir grup birden fazla doğrulama içerir; bu sayı tüm olası senaryoların kapsandığı anlamına gelmez. Yeni commitlerin durumu [Actions](https://github.com/aliselman24/veterinary-clinic-management/actions) üzerinden takip edilir.

<a name="demo"></a>

## Sunum / demo sırası

1. Admin ile giriş yap; klinik, çalışma saatleri, hizmet, uzmanlık ve hekim tanımla. Gelecek bir gün için çalışma saatlerine uygun hekim müsaitliği ekle.
2. Ayrı bir tarayıcı oturumunda üye hesabını oluştur ve doğrula; evcil hayvan ekle. Randevu formundan hizmet ve hekim seç, API'den dönen uygun bir saate talep oluştur.
3. Aynı hekim ve çakışan saatin yeniden rezerve edilemediğini göster. Hekim hesabıyla randevuyu onayla, tamamla ve muayene notu gir; bir aşı kaydı oluştur.
4. Üye hesabına dön; randevu durumunu, notu ve aşı takvimini kontrol et. İkinci üyenin başka bir üyeye ait kayda erişemediğini doğrula.
5. MCP Erişimi ekranından token al; Inspector ile üç aracı dene. Yeni rezervasyon için boş bir saat seç. Tokenı paylaşma.
6. GitHub Actions ekranından güncel derleme ve smoke test sonucunu, README üzerinden mimari, ER şeması ve kayıtlı ekran görüntülerini göster.

<a name="arayuz"></a>

## 🖥️ Arayüz

| Ekran | İncele |
| --- | --- |
| Ana sayfa | [Razor View](Views/Home/Index.cshtml) · [Ana sayfada kullanılan illüstrasyon](wwwroot/images/clinic-hero.webp) |
| Yönetim paneli | [Genel Bakış](Areas/Admin/Views/Dashboard/Index.cshtml) |
| Evcil hayvan kayıtları | [Liste](Views/Pets/Index.cshtml) · [Kayıt detayı](Views/Pets/Details.cshtml) |

![Demo kayıtlarıyla Admin paneli](docs/evidence/admin.png)

![390 px genişlikte randevu formu ve REST API’den gelen uygun saatler](docs/evidence/randevu-mobil.png)

<a name="depo"></a>

## 📁 Depo Yapısı

```text
VeterinerKlinigi/
├── Areas/
│   ├── Admin/             Yönetim paneli ve yönetim ekranları
│   └── Identity/          Özelleştirilmiş kayıt ve giriş sayfaları
├── Controllers/           Ana sayfa ve evcil hayvan controller’ları
├── Data/
│   └── Migrations/        Identity ve klinik veri şeması
├── docs/                  README banner’ı
├── Infrastructure/        Model binding ve gün yardımcıları
├── Models/                 Klinik, hekim, evcil hayvan ve sağlık varlıkları
├── Services/               İş kuralları ve DTO’lar
├── ViewModels/             Üye ekranlarının form modelleri
├── Views/                  Razor View’ları
├── wwwroot/                CSS, JavaScript ve grafik varlıkları
├── Program.cs              Servis kayıtları ve uygulama rotaları
└── VeterinerKlinigi.csproj  .NET hedefi ve paket bağımlılıkları
```

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.

[![Yıldızlar](https://img.shields.io/github/stars/aliselman24/veterinary-clinic-management?style=flat-square&label=Y%C4%B1ld%C4%B1z&color=0F766E)](https://github.com/aliselman24/veterinary-clinic-management/stargazers)
[![Fork sayısı](https://img.shields.io/github/forks/aliselman24/veterinary-clinic-management?style=flat-square&label=Fork&color=17365D)](https://github.com/aliselman24/veterinary-clinic-management/forks)
[![Son commit](https://img.shields.io/github/last-commit/aliselman24/veterinary-clinic-management/main?style=flat-square&label=Son%20commit&color=0F766E)](https://github.com/aliselman24/veterinary-clinic-management/commits/main/)
