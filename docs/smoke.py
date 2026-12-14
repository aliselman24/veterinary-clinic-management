import datetime as dt
from concurrent.futures import ThreadPoolExecutor
import html
import http.cookiejar
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid


BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5294"
PASSWORD = "Smoke-" + uuid.uuid4().hex + "!9"
TAG = uuid.uuid4().hex[:8]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        return None


class Browser:
    def __init__(self):
        self.client = urllib.request.build_opener(
            NoRedirect(), urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def request(self, path, status=200, data=None, headers=None):
        request = urllib.request.Request(urllib.parse.urljoin(BASE, path), data, headers or {})
        try:
            response = self.client.open(request, timeout=20)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            body = response.read().decode("utf-8")
            if response.code != status:
                raise AssertionError(f"{path}: expected {status}, received {response.code}")
            return body, response.headers.get("Location", "")

    def form(self, path, fields, status=302, from_path=None):
        page, _ = self.request(from_path or path)
        token = re.search(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', page)
        assert token, f"No antiforgery token on {from_path or path}"
        data = urllib.parse.urlencode({**fields, "__RequestVerificationToken": token[1]}).encode()
        return self.request(path, status, data)

    def login(self, email, password):
        self.form("/Identity/Account/Login", {"Input.Email": email, "Input.Password": password})


def member(label):
    browser = Browser()
    email = f"{label}-{TAG}@example.test"
    _, path = browser.form("/Identity/Account/Register", {
        "Input.Email": email, "Input.Password": PASSWORD, "Input.ConfirmPassword": PASSWORD})
    page, _ = browser.request(path)
    link = re.search(r'href="([^"]*ConfirmEmail[^"]+)"', page)
    assert link, "Missing development verification link"
    browser.request(html.unescape(link[1]))
    browser.login(email, PASSWORD)
    return browser


def created_id(location):
    match = re.search(r"/(\d+)(?:\?|$)", location)
    assert match, f"No record ID in {location}"
    return int(match[1])


def mcp(browser, method, params=None, token=None, status=200):
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if token:
        headers["Authorization"] = "Bearer " + token
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
    body, _ = browser.request("/mcp", status, json.dumps(payload).encode(), headers)
    if status != 200:
        return {}
    if body.startswith("event:") or body.startswith("data:"):
        body = next(line[6:] for line in body.splitlines() if line.startswith("data: "))
    return json.loads(body)["result"]


def call(token, name, args):
    return mcp(Browser(), "tools/call", {"name": name, "arguments": args}, token)


def main():
    today = dt.date.today()
    date = today + dt.timedelta(days=1)
    admin = Browser()
    admin.login(os.environ["DemoAdmin__Email"], os.environ["DemoAdmin__Password"])
    admin.request("/Admin/Dashboard")
    _, clinic_link = admin.form("/Admin/Clinics/Create", {"Name": f"Smoke {TAG}", "Address": "Test adresi"})
    clinic = created_id(clinic_link)
    admin.form("/Admin/WorkingHours/Create", {
        "ClinicId": clinic, "DayOfWeek": date.strftime("%A"), "OpensAt": "09:00", "ClosesAt": "15:00"
    }, from_path=f"/Admin/WorkingHours/Create?clinicId={clinic}")
    _, service_link = admin.form("/Admin/Services/Create", {
        "ClinicId": clinic, "Name": "Smoke muayene", "DurationMinutes": 30, "Fee": 100})
    services_page, _ = admin.request(service_link)
    edit = re.search(r'href="(/Admin/Services/Edit/\d+)"', services_page)
    assert edit, "New service missing from the clinic list"
    service = created_id(edit[1])
    vet_email = f"vet-{TAG}@example.test"
    _, vet_link = admin.form("/Admin/Veterinarians/Create", {
        "ClinicId": clinic, "FullName": "Smoke hekim", "Email": vet_email, "Password": PASSWORD,
        "SelectedServiceIds": service})
    vet_id = created_id(vet_link)
    admin.form("/Admin/Availabilities/Create", {
        "VeterinarianId": vet_id, "Date": date, "StartsAt": "09:00", "EndsAt": "15:00"
    }, from_path=f"/Admin/Availabilities/Create?veterinarianId={vet_id}")
    # Invalid shifts must be rejected before they can affect the slot calendar.
    hour_fields = {"ClinicId": clinic, "DayOfWeek": date.strftime("%A")}
    invalid_hour, _ = admin.form("/Admin/WorkingHours/Create", {
        **hour_fields, "OpensAt": "10:00", "ClosesAt": "16:00"
    }, status=200, from_path=f"/Admin/WorkingHours/Create?clinicId={clinic}")
    assert "çakışıyor" in html.unescape(invalid_hour), "Overlapping clinic shift was not rejected"
    availability_fields = {"VeterinarianId": vet_id, "Date": date}
    for starts_at, ends_at, expected in (
        ("10:00", "11:00", "çakışıyor"),
        ("08:00", "09:00", "içinde olmalıdır"),
    ):
        invalid_slot, _ = admin.form("/Admin/Availabilities/Create", {
            **availability_fields, "StartsAt": starts_at, "EndsAt": ends_at
        }, status=200, from_path=f"/Admin/Availabilities/Create?veterinarianId={vet_id}")
        assert expected in html.unescape(invalid_slot), f"Invalid availability {starts_at}-{ends_at} was not rejected"
    print("PASS Admin giriş ve klinik, hizmet, hekim, müsaitlik oluşturma")
    print("PASS Klinik çalışma saati çakışması, hekim müsaitlik çakışması ve mesai sınırı")

    owner, other = member("owner"), member("other")
    _, pet_link = owner.form("/Pets/Create", {
        "Name": f"Pamuk-{TAG}", "Species": "Kedi", "Breed": "Tekir",
        "BirthDate": today - dt.timedelta(days=300), "WeightKg": 4})
    pet = created_id(pet_link)
    owner.request(pet_link)
    query = f"/api/member/available-slots?serviceId={service}&date={date}&veterinarianId={vet_id}"
    Browser().request(query, 401)
    admin.request(query, 403)
    owner.request(f"/api/member/available-slots?serviceId={service}", 400)
    owner.request(f"/api/member/available-slots?serviceId=0&date={date}", 400)
    owner.request(f"/api/member/available-slots?serviceId={service}&date=invalid", 400)
    owner.request("/api/member/pets/0/vaccinations", 400)
    _, anonymous_admin = Browser().request("/Admin/Dashboard", 302)
    assert "Login" in anonymous_admin
    _, member_admin = owner.request("/Admin/Dashboard", 302)
    assert "AccessDenied" in member_admin
    slots = json.loads(owner.request(query)[0])
    expected_starts = [(dt.datetime.combine(date, dt.time(9)) + dt.timedelta(minutes=15 * i)).strftime("%H:%M:%S")
        for i in range(23)]
    assert [slot["startsAt"] for slot in slots] == expected_starts
    assert slots[-1]["endsAt"] == "15:00:00"
    assert all(slot["veterinarianId"] == vet_id and slot["clinicId"] == clinic
        and slot["date"] == str(date) for slot in slots)
    assert json.loads(owner.request(f"/api/member/available-slots?serviceId={service}&date={date + dt.timedelta(days=1)}")[0]) == []
    print("PASS 15 dakikalık saat aralığı, son randevu sınırı, boş takvim ve Admin rolü")
    page, _ = owner.request("/Appointments/Create")
    assert "/api/member/available-slots?" in page
    print("PASS REST 200/400/401/403 ve Razor bağlantısı")

    mcp(Browser(), "tools/list", status=401)
    mcp(owner, "tools/list", status=401)
    mcp(Browser(), "tools/list", token="invalid-token", status=401)
    _, anonymous_redirect = Browser().request("/Integration", 302)
    assert "Login" in anonymous_redirect
    _, admin_redirect = admin.request("/Integration", 302)
    assert "AccessDenied" in admin_redirect
    owner.request("/Integration/Token", 400, data=b"")
    owner.request(f"/api/member/pets/{pet}/vaccinations")
    print("PASS MCP bearer zorunluluğu, geçersiz token, rol ve CSRF kontrolleri")
    token_response, _ = owner.form("/Integration/Token", {}, 200, from_path="/Integration")
    token = json.loads(token_response)["accessToken"]
    tools = mcp(Browser(), "tools/list", token=token)["tools"]
    assert {tool["name"] for tool in tools} == {"uygun_saatler", "asi_takvimi", "randevu_olustur"}
    assert not call(token, "uygun_saatler", {"hizmetId": service, "tarih": str(date)}).get("isError")
    assert not call(token, "asi_takvimi", {"hayvanAdi": f"Pamuk-{TAG}"}).get("isError")
    booking = {"hayvanId": pet, "hekimId": vet_id, "hizmetId": service, "tarih": str(date), "saat": "09:00"}
    for invalid in (
        {**booking, "tarih": str(today - dt.timedelta(days=1))},
        {**booking, "tarih": str(date + dt.timedelta(days=1))},
        {**booking, "saat": "08:45"},
        {**booking, "saat": "14:45"},
        {**booking, "saat": "23:45"},
    ):
        assert call(token, "randevu_olustur", invalid).get("isError"), f"Invalid booking accepted: {invalid}"
    assert json.loads(owner.request(query)[0]) == slots, "Invalid bookings changed available slots"
    print("PASS Geçmiş tarih, müsait olmayan gün, mesai dışı saat ve gün sonu rezervasyon engelleri")
    result = call(token, "randevu_olustur", booking)
    assert not result.get("isError"), result
    appointment = json.loads(result["content"][0]["text"])["id"]
    assert call(token, "randevu_olustur", {**booking, "saat": "09:15"}).get("isError")
    assert not any(row["startsAt"] == "09:15:00" for row in json.loads(owner.request(query)[0]))
    own_slots = json.loads(owner.request(f"{query}&excludeAppointmentId={appointment}")[0])
    assert any(row["startsAt"] == "09:00:00" for row in own_slots)
    detail = f"/Appointments/Details/{appointment}"
    owner.request(detail)
    spare = {**booking, "saat": "11:00"}
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: call(token, "randevu_olustur", spare), range(2)))
    created = [entry for entry in results if not entry.get("isError")]
    assert len(created) == 1
    spare_id = json.loads(created[0]["content"][0]["text"])["id"]
    owner.form(f"/Appointments/Edit/{spare_id}", {
        "Id": spare_id, "PetId": pet, "VeterinarianId": vet_id, "ClinicServiceId": service,
        "Date": date, "StartTime": "12:00"})
    owner.form(f"/Appointments/Delete/{spare_id}", {})
    owner.request(f"/Appointments/Details/{spare_id}", 404)
    rejected = call(token, "randevu_olustur", {**booking, "saat": "13:00"})
    rejected_id = json.loads(rejected["content"][0]["text"])["id"]
    admin.form(f"/Admin/Appointments/Reject/{rejected_id}", {}, from_path=f"/Admin/Appointments/Details/{rejected_id}")
    assert "Reddedildi" in html.unescape(owner.request(f"/Appointments/Details/{rejected_id}")[0])
    assert any(row["startsAt"] == "13:00:00" for row in json.loads(owner.request(query)[0])), "Rejected booking did not release the slot"
    _, protected_pet_redirect = owner.form(f"/Pets/Delete/{pet}", {})
    assert protected_pet_redirect.endswith(f"/{pet}"), "Pet with appointment history was not protected"
    owner.request(pet_link)
    print("PASS Reddedilen randevu saati yeniden açılır, bağlı randevusu olan hayvan silinemez")
    print("PASS MCP 401, üç araç, randevu yazma ve hizmet süresi çakışma kontrolü")
    print("PASS Eşzamanlı rezervasyon, üye randevu güncelleme/silme ve Admin reddi")

    vet = Browser()
    vet.login(vet_email, PASSWORD)
    vet.request(query, 403)
    _, member_redirect = owner.request(f"/VetAppointments/Details/{appointment}", 302)
    assert "AccessDenied" in member_redirect
    vet_detail = f"/VetAppointments/Details/{appointment}"
    vet.form(f"/VetAppointments/Approve/{appointment}", {}, from_path=vet_detail)
    vet.form(f"/VetAppointments/Complete/{appointment}", {}, from_path=vet_detail)
    owner.request(f"{query}&excludeAppointmentId={appointment}", 409)
    _, completed_edit_redirect = owner.request(f"/Appointments/Edit/{appointment}", 302)
    assert completed_edit_redirect.endswith(f"/{appointment}")
    _, completed_delete_redirect = owner.form(f"/Appointments/Delete/{appointment}", {})
    assert completed_delete_redirect.endswith(f"/{appointment}")
    owner.request(detail)
    print("PASS Tamamlanan randevu üye tarafından düzenlenemez veya silinemez")
    vet.form(f"/VetAppointments/SaveExaminationNote/{appointment}", {
        "notes": "Smoke muayene notu"}, from_path=vet_detail)
    assert "Smoke muayene notu" in owner.request(detail)[0]
    vet.form("/Vaccinations/Create", {"PetId": pet, "VaccineName": "Smoke asi",
        "AdministeredOn": today, "NextDoseOn": today + dt.timedelta(days=30)},
        from_path=f"/Vaccinations/Create?petId={pet}")
    vaccine = json.loads(owner.request(f"/api/member/pets/{pet}/vaccinations")[0])[0]
    assert vaccine["vaccineName"] == "Smoke asi"
    vaccine_id = vaccine["id"]
    vet.form(f"/Vaccinations/Edit/{vaccine_id}", {"Id": vaccine_id, "PetId": pet, "VaccineName": "Smoke doz",
        "AdministeredOn": today})
    assert json.loads(owner.request(f"/api/member/pets/{pet}/vaccinations")[0])[0]["vaccineName"] == "Smoke doz"
    vet.form(f"/Vaccinations/Delete/{vaccine_id}", {})
    assert json.loads(owner.request(f"/api/member/pets/{pet}/vaccinations")[0]) == []
    print("PASS Hekim onayı, tamamlama, muayene notu ve aşı CRUD")

    for path in (pet_link, detail):
        response, location = other.request(path, 302)
        assert "AccessDenied" in location
    other.request(f"/api/member/pets/{pet}/vaccinations", 404)
    other.request(f"{query}&excludeAppointmentId={appointment}", 404)
    _, forbidden_delete = other.form(f"/Appointments/Delete/{appointment}", {}, from_path="/Integration")
    assert "AccessDenied" in forbidden_delete
    owner.request(detail)
    other_response, _ = other.form("/Integration/Token", {}, 200, from_path="/Integration")
    other_token = json.loads(other_response)["accessToken"]
    assert call(other_token, "asi_takvimi", {"hayvanAdi": f"Pamuk-{TAG}"}).get("isError")
    assert call(other_token, "randevu_olustur", {**booking, "saat": "10:00"}).get("isError")
    print("PASS İkinci üye için MVC, REST ve MCP sahiplik kontrolleri")

    spare_pet_fields = {"Name": "Silinecek", "Species": "Kedi", "Breed": "Tekir",
        "BirthDate": today - dt.timedelta(days=300), "WeightKg": 4}
    _, spare_pet_link = owner.form("/Pets/Create", spare_pet_fields)
    spare_pet = created_id(spare_pet_link)
    owner.form(f"/Pets/Edit/{spare_pet}", {**spare_pet_fields, "Id": spare_pet, "Name": "Güncellendi"})
    assert "Güncellendi" in html.unescape(owner.request(spare_pet_link)[0])
    owner.form(f"/Pets/Delete/{spare_pet}", {})
    owner.request(spare_pet_link, 404)
    print("PASS Evcil hayvan CRUD")

    _, disposable_link = admin.form("/Admin/Clinics/Create", {"Name": "Geçici klinik", "Address": "Test"})
    disposable_clinic = created_id(disposable_link)
    admin.form(f"/Admin/Clinics/Edit/{disposable_clinic}", {
        "Id": disposable_clinic, "Name": "Düzenlenen klinik", "Address": "Test"})
    assert "Düzenlenen klinik" in html.unescape(admin.request(disposable_link)[0])
    _, list_link = admin.form("/Admin/Services/Create", {
        "ClinicId": disposable_clinic, "Name": "Geçici hizmet", "DurationMinutes": 45, "Fee": 40})
    listing, _ = admin.request(list_link)
    service_edit = re.search(r'href="(/Admin/Services/Edit/\d+)"', listing)[1]
    disposable_service = created_id(service_edit)
    admin.form(service_edit, {
        "Id": disposable_service, "ClinicId": disposable_clinic,
        "Name": "Düzenlenen hizmet", "DurationMinutes": 45, "Fee": 40})
    assert "Düzenlenen hizmet" in html.unescape(admin.request(list_link)[0])
    _, disposable_vet_link = admin.form("/Admin/Veterinarians/Create", {
        "ClinicId": disposable_clinic, "FullName": "Geçici hekim", "Email": f"spare-{TAG}@example.test",
        "Password": PASSWORD, "SelectedServiceIds": disposable_service})
    disposable_vet = created_id(disposable_vet_link)
    admin.form(f"/Admin/Veterinarians/Edit/{disposable_vet}", {
        "Id": disposable_vet, "ClinicId": disposable_clinic, "FullName": "Düzenlenen hekim",
        "SelectedServiceIds": disposable_service})
    assert "Düzenlenen hekim" in html.unescape(admin.request(disposable_vet_link)[0])
    admin.form(f"/Admin/Veterinarians/Delete/{disposable_vet}", {})
    admin.request(disposable_vet_link, 404)
    admin.form(f"/Admin/Services/Delete/{disposable_service}", {})
    admin.request(service_edit, 404)
    admin.form(f"/Admin/Clinics/Delete/{disposable_clinic}", {})
    admin.request(disposable_link, 404)
    print("PASS Klinik, hizmet ve hekim CRUD")


if __name__ == "__main__":
    main()
