/* ==========================================================================
   app.js — logika peta web interaktif (SPEC-04)
   --------------------------------------------------------------------------
   Alur file ini:
     1. Siapkan peta + dua basemap.
     2. Muat GeoJSON dari folder data/.
     3. Pasang popup, pencarian, legenda, panel angka, dan tombol kembali.
     4. (Opsional) klik peta -> hitung halte terdekat dengan Turf.js.

   Catatan penting:
   - Angka panel diambil dari data/ringkasan.json, yang dibuat skrip 04 dari
     stat_ringkasan.csv. Jangan mengetik angka di file ini.
   - Tidak ada API key. Hanya Leaflet & Turf.js dari CDN versi dipin.
   ========================================================================== */

// --------------------------------------------------------------------------
// 1. Peta dasar
// --------------------------------------------------------------------------
const peta = L.map("peta", {
  center: [-7.285, 112.78],
  zoom: 14,
  minZoom: 11,
  maxZoom: 19,
});

// Atribusi wajib untuk data OSM (ODbL).
peta.attributionControl.setPrefix("Leaflet");
peta.attributionControl.addAttribution(
  '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors (ODbL)'
);

const basemapOSM = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors (ODbL)',
});

const basemapTerang = L.tileLayer(
  "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png",
  {
    maxZoom: 20,
    attribution:
      '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors (ODbL) · © <a href="https://carto.com/attributions">CARTO</a>',
  }
);

basemapOSM.addTo(peta);
L.control.scale({ imperial: false }).addTo(peta);

// --------------------------------------------------------------------------
// 2. Warna dan label (dipakai peta + legenda, supaya konsisten)
// --------------------------------------------------------------------------
const WARNA = {
  kelurahan: "#495057",
  permukiman: "#adb5bd",
  buffer400: "#4dabf7",
  buffer800: "#1971c2",
  service: "#0ca678",
  blindspot: "#5f3dc4",
  halte: "#e8590c",
};

const STATUS_KAMPUS = {
  terlayani_400: { warna: "#2b8a3e", label: "Terlayani ≤ 400 m" },
  terlayani_800: { warna: "#e8590c", label: "Terlayani 400–800 m" },
  blindspot: { warna: "#c92a2a", label: "Blindspot > 800 m" },
};

// --------------------------------------------------------------------------
// 3. Fungsi bantu
// --------------------------------------------------------------------------
const angka = new Intl.NumberFormat("id-ID", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

/** Amankan teks sebelum dimasukkan ke HTML popup. */
function esc(nilai) {
  return String(nilai ?? "").replace(/[&<>"]/g, (huruf) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
  }[huruf]));
}

/** Muat satu file GeoJSON; bila gagal, tampilkan pesan yang jelas. */
async function muatGeoJSON(url) {
  const jawab = await fetch(url);
  if (!jawab.ok) throw new Error(`${url} -> HTTP ${jawab.status}`);
  return jawab.json();
}

// --------------------------------------------------------------------------
// 4. Wadah layer (dibuat kosong, diisi setelah data dimuat)
// --------------------------------------------------------------------------
const lapisan = {
  kelurahan: L.geoJSON(null, {
    style: {
      color: WARNA.kelurahan,
      weight: 1.2,
      dashArray: "4 3",
      fill: false,
    },
    onEachFeature: (fitur, layer) => {
      layer.bindPopup(
        `<strong>${esc(fitur.properties.kelurahan)}</strong><br>` +
          `Luas wilayah: ${angka.format(fitur.properties.luas_ha)} ha`
      );
    },
  }),

  permukiman: L.geoJSON(null, {
    style: {
      color: "#868e96",
      weight: 1,
      fillColor: WARNA.permukiman,
      fillOpacity: 0.45,
    },
    onEachFeature: (fitur, layer) => {
      layer.bindPopup(
        `<strong>Area permukiman</strong><br>` +
          `Sumber: ${esc(fitur.properties.sumber)}<br>` +
          `Luas: ${angka.format(fitur.properties.luas_ha)} ha`
      );
    },
  }),

  buffer_400: L.geoJSON(null, {
    style: {
      color: WARNA.buffer400,
      weight: 2,
      fill: false,
    },
    onEachFeature: (fitur, layer) => {
      layer.bindPopup(
        `<strong>Buffer 400 m</strong><br>` +
          `Radius garis lurus dari semua halte.<br>` +
          `Luas area buffer: ${angka.format(fitur.properties.luas_ha)} ha`
      );
    },
  }),

  buffer_800: L.geoJSON(null, {
    style: {
      color: WARNA.buffer800,
      weight: 2,
      dashArray: "6 4",
      fill: false,
    },
    onEachFeature: (fitur, layer) => {
      layer.bindPopup(
        `<strong>Buffer 800 m</strong><br>` +
          `Radius garis lurus dari semua halte.<br>` +
          `Luas area buffer: ${angka.format(fitur.properties.luas_ha)} ha`
      );
    },
  }),

  service_area_800: L.geoJSON(null, {
    style: {
      color: WARNA.service,
      weight: 1.5,
      dashArray: "4 4",
      fillColor: WARNA.service,
      fillOpacity: 0.08,
    },
    onEachFeature: (fitur, layer) => {
      layer.bindPopup(
        `<strong>Service area jalan kaki 800 m</strong><br>` +
          `Area yang dapat dicapai dengan berjalan mengikuti jaringan jalan ` +
          `(buffer 50 m di kiri-kanan jalan).<br>` +
          `Luas: ${angka.format(fitur.properties.luas_ha)} ha`
      );
    },
  }),

  blindspot_jalan_800: L.geoJSON(null, {
    style: {
      color: WARNA.blindspot,
      weight: 1,
      fillColor: WARNA.blindspot,
      fillOpacity: 0.35,
    },
    onEachFeature: (fitur, layer) => {
      layer.bindPopup(
        `<strong>Blindspot jalan kaki 800 m</strong><br>` +
          `Permukiman di luar jangkauan jalan kaki 800 m.<br>` +
          `Luas: ${angka.format(fitur.properties.luas_ha)} ha<br>` +
          `<em>Angka ini batas atas blindspot (lihat panel info).</em>`
      );
    },
  }),

  // Halte dibuat sebagai titik (circleMarker), bukan poligon.
  halte: L.geoJSON(null, {
    pointToLayer: (fitur, latlng) =>
      L.circleMarker(latlng, {
        radius: 4.5,
        color: "#ffffff",
        weight: 1,
        fillColor: WARNA.halte,
        fillOpacity: 1,
        bubblingMouseEvents: false,
      }),
    onEachFeature: (fitur, layer) => {
      const p = fitur.properties;
      const operator = p.operator
        ? `<br>Operator: ${esc(p.operator)}`
        : "<br>Operator: tidak tercatat di OSM";
      layer.bindPopup(
        `<strong>${esc(p.nama)}</strong>${operator}<br>` +
          `Kelurahan: ${esc(p.kelurahan)}<br>` +
          `Di dalam wilayah studi: ${p.dalam_wilayah ? "ya" : "tidak"}`
      );
      layer.bindTooltip(esc(p.nama), { direction: "top", offset: [0, -4] });
    },
  }),

  kampus: L.geoJSON(null, {
    style: (fitur) => {
      const status = STATUS_KAMPUS[fitur.properties.status] || {
        warna: "#495057",
      };
      return {
        color: status.warna,
        weight: 1.5,
        fillColor: status.warna,
        fillOpacity: 0.18,
      };
    },
    onEachFeature: (fitur, layer) => {
      const p = fitur.properties;
      const status = STATUS_KAMPUS[p.status] || { label: p.status };
      const jarakJalan =
        p.jarak_jalan_m === null || p.jarak_jalan_m === undefined
          ? "tidak terhubung jaringan"
          : `${angka.format(p.jarak_jalan_m)} m (lewat jalan)`;
      layer.bindPopup(
        `<strong>${esc(p.nama)}</strong><br>` +
          `Kelurahan: ${esc(p.kelurahan)}<br>` +
          `Status: <strong>${esc(status.label)}</strong><br>` +
          `Jarak ke halte terdekat: ${esc(jarakJalan)}<br>` +
          `Jarak garis lurus: ${angka.format(p.jarak_garis_m)} m`
      );
      layer.bindTooltip(esc(p.nama), { sticky: true });
      layer.options.bubblingMouseEvents = false;
    },
  }),
};

// --------------------------------------------------------------------------
// 5. Muat semua data lalu pasang kontrol
// --------------------------------------------------------------------------
const berkas = {
  kelurahan: "data/kelurahan.geojson",
  halte: "data/halte.geojson",
  kampus: "data/kampus.geojson",
  permukiman: "data/permukiman.geojson",
  buffer_400: "data/buffer_400.geojson",
  buffer_800: "data/buffer_800.geojson",
  service_area_800: "data/service_area_800.geojson",
  blindspot_jalan_800: "data/blindspot_jalan_800.geojson",
};

const indeksCari = []; // daftar nama halte/kampus untuk kolom pencarian
let batasStudi = null; // dipakai tombol "Kembali ke wilayah studi"
let titikHalte = null; // FeatureCollection Turf untuk hitung jarak

async function muatSemua() {
  for (const [kunci, url] of Object.entries(berkas)) {
    try {
      const data = await muatGeoJSON(url);
      lapisan[kunci].addData(data);
    } catch (galat) {
      console.error("Gagal memuat", url, galat);
      document.getElementById("angka-kunci").innerHTML =
        "<p><strong>Data tidak bisa dimuat.</strong> Jalankan halaman lewat " +
        "server lokal: <code>python -m http.server</code> di folder " +
        "<code>source_code</code> (jangan buka file HTML langsung).</p>";
      return;
    }
  }

  // --- susun indeks pencarian ---------------------------------------------
  lapisan.halte.eachLayer((layer) => {
    const p = layer.feature.properties;
    indeksCari.push({
      nama: p.nama,
      tipe: "Halte",
      pusat: () => layer.getLatLng(),
      buka: () => layer.openPopup(),
    });
  });

  lapisan.kampus.eachLayer((layer) => {
    const p = layer.feature.properties;
    indeksCari.push({
      nama: p.nama,
      tipe: "Kampus",
      pusat: () => layer.getBounds().getCenter(),
      buka: () => layer.openPopup(),
    });
  });
  indeksCari.sort((a, b) => a.nama.localeCompare(b.nama, "id"));

  // --- titik halte untuk Turf (longitude, latitude) -----------------------
  const fiturHalte = [];
  lapisan.halte.eachLayer((layer) => {
    const titik = layer.getLatLng();
    fiturHalte.push(
      turf.point([titik.lng, titik.lat], { nama: layer.feature.properties.nama })
    );
  });
  titikHalte = turf.featureCollection(fiturHalte);

  // --- susun batas wilayah studi untuk tombol kembali ---------------------
  batasStudi = lapisan.kelurahan.getBounds();
  peta.fitBounds(batasStudi, { padding: [12, 12] });

  // --- layer yang aktif saat halaman dibuka -------------------------------
  lapisan.kelurahan.addTo(peta);
  lapisan.service_area_800.addTo(peta);
  lapisan.blindspot_jalan_800.addTo(peta);
  lapisan.halte.addTo(peta);
  lapisan.kampus.addTo(peta);
  lapisan.halte.bringToFront();

  pasangKontrol();
  perbaruiLegenda();
  await isiPanelAngka();
}

// --------------------------------------------------------------------------
// 6. Kontrol layer + legenda
// --------------------------------------------------------------------------
const namaLayer = {
  kelurahan: "Batas kelurahan",
  permukiman: "Permukiman",
  halte: "Halte",
  kampus: "Kampus (status warna)",
  buffer_400: "Buffer 400 m",
  buffer_800: "Buffer 800 m",
  service_area_800: "Service area jalan kaki 800 m",
  blindspot_jalan_800: "Blindspot jalan kaki 800 m",
};

function pasangKontrol() {
  const dasar = {
    "OpenStreetMap (standar)": basemapOSM,
    "Carto Positron (terang)": basemapTerang,
  };
  const overlay = {};
  for (const [kunci, nama] of Object.entries(namaLayer)) {
    overlay[nama] = lapisan[kunci];
  }
  L.control
    .layers(dasar, overlay, {
      position: "topleft",
      collapsed: window.innerWidth <= 700,
    })
    .addTo(peta);

  peta.on("overlayadd overlayremove", perbaruiLegenda);
}

const LEGENDA = {
  kelurahan: [{ warna: WARNA.kelurahan, label: "Batas kelurahan", bentuk: "garis putus-putus" }],
  halte: [{ warna: WARNA.halte, label: "Halte angkutan umum", bentuk: "titik" }],
  kampus: [
    { warna: STATUS_KAMPUS.terlayani_400.warna, label: "Kampus terlayani ≤ 400 m", bentuk: "area" },
    { warna: STATUS_KAMPUS.terlayani_800.warna, label: "Kampus terlayani 400–800 m", bentuk: "area" },
    { warna: STATUS_KAMPUS.blindspot.warna, label: "Kampus blindspot > 800 m", bentuk: "area" },
  ],
  permukiman: [{ warna: WARNA.permukiman, label: "Area permukiman", bentuk: "area" }],
  buffer_400: [{ warna: WARNA.buffer400, label: "Buffer garis lurus 400 m", bentuk: "garis" }],
  buffer_800: [{ warna: WARNA.buffer800, label: "Buffer garis lurus 800 m", bentuk: "garis putus-putus" }],
  service_area_800: [{ warna: WARNA.service, label: "Service area jalan kaki 800 m", bentuk: "area bergaris" }],
  blindspot_jalan_800: [{ warna: WARNA.blindspot, label: "Blindspot jalan kaki 800 m", bentuk: "area" }],
};

function perbaruiLegenda() {
  const ul = document.getElementById("legenda");
  ul.innerHTML = "";
  for (const [kunci, butir] of Object.entries(LEGENDA)) {
    if (!peta.hasLayer(lapisan[kunci])) continue;
    for (const b of butir) {
      const li = document.createElement("li");
      const contoh = document.createElement("span");
      contoh.className = "contoh";
      contoh.style.background = b.warna;
      const teks = document.createElement("span");
      teks.className = "keterangan";
      teks.innerHTML = `${esc(b.label)} <span class="bentuk">(${esc(b.bentuk)})</span>`;
      li.append(contoh, teks);
      ul.append(li);
    }
  }
  if (!ul.children.length) {
    ul.innerHTML = '<li><em>Tidak ada layer yang aktif.</em></li>';
  }
}

// --------------------------------------------------------------------------
// 7. Panel angka (sumber: data/ringkasan.json)
// --------------------------------------------------------------------------
async function isiPanelAngka() {
  const wadah = document.getElementById("angka-kunci");
  let data;
  try {
    data = await muatGeoJSON("data/ringkasan.json");
  } catch (galat) {
    wadah.textContent = "ringkasan.json tidak bisa dimuat.";
    console.error(galat);
    return;
  }

  const cari = (analisis, ambang) =>
    data.baris.find((b) => b.analisis === analisis && b.ambang_m === ambang);

  const persen = (nilai) =>
    nilai === null || nilai === undefined ? "–" : `${angka.format(nilai)} %`;

  const baris = [];
  baris.push(
    `<tr><th>Luas permukiman</th><td class="angka">${angka.format(
      data.luas_permukiman_ha
    )} ha</td></tr>`
  );
  for (const ambang of [400, 800]) {
    const garis = cari("blindspot_garis", ambang);
    const jalan = cari("blindspot_jalan", ambang);
    baris.push(
      `<tr><th>Blindspot garis ${ambang} m</th>` +
        `<td class="angka">${angka.format(garis.luas_ha)} ha<br>` +
        `(${persen(garis.persen_permukiman)})</td></tr>`
    );
    baris.push(
      `<tr><th>Blindspot jalan kaki ${ambang} m</th>` +
        `<td class="angka">${angka.format(jalan.luas_ha)} ha<br>` +
        `(${persen(jalan.persen_permukiman)})</td></tr>`
    );
  }

  // Jumlah halte & kampus dihitung dari data yang sedang ditampilkan.
  let jumlahHalte = 0;
  lapisan.halte.eachLayer(() => jumlahHalte++);
  const statusKampus = { terlayani_400: 0, terlayani_800: 0, blindspot: 0 };
  lapisan.kampus.eachLayer((layer) => {
    const s = layer.feature.properties.status;
    if (statusKampus[s] !== undefined) statusKampus[s]++;
  });

  baris.push(
    `<tr><th>Halte di data</th><td class="angka">${jumlahHalte} titik</td></tr>`
  );
  baris.push(
    `<tr><th>Kampus terlayani ≤ 400 m</th><td class="angka">${statusKampus.terlayani_400}</td></tr>`
  );
  baris.push(
    `<tr><th>Kampus terlayani 400–800 m</th><td class="angka">${statusKampus.terlayani_800}</td></tr>`
  );
  baris.push(
    `<tr><th>Kampus blindspot &gt; 800 m</th><td class="angka">${statusKampus.blindspot}</td></tr>`
  );

  wadah.innerHTML = `<table>${baris.join("")}</table>`;
}

// --------------------------------------------------------------------------
// 8. Pencarian halte/kampus
// --------------------------------------------------------------------------
const inputCari = document.getElementById("input-cari");
const daftarSaran = document.getElementById("saran");
let saranAktif = -1;
let hasilCari = [];

function tampilkanSaran(kata) {
  const kunci = kata.trim().toLowerCase();
  daftarSaran.innerHTML = "";
  saranAktif = -1;
  if (!kunci) {
    daftarSaran.hidden = true;
    return;
  }

  // Utamakan nama yang diawali kata kunci, lalu yang mengandung kata kunci.
  hasilCari = indeksCari
    .filter((item) => item.nama && item.nama.toLowerCase().includes(kunci))
    .sort((a, b) => {
      const aAwal = a.nama.toLowerCase().startsWith(kunci) ? 0 : 1;
      const bAwal = b.nama.toLowerCase().startsWith(kunci) ? 0 : 1;
      return aAwal - bAwal || a.nama.localeCompare(b.nama, "id");
    })
    .slice(0, 8);

  if (!hasilCari.length) {
    daftarSaran.innerHTML = "<li><em>Tidak ditemukan.</em></li>";
    daftarSaran.hidden = false;
    return;
  }

  hasilCari.forEach((item, i) => {
    const li = document.createElement("li");
    li.dataset.indeks = String(i);
    li.innerHTML =
      `<span class="tipe ${item.tipe === "Halte" ? "halte" : "kampus"}">` +
      `${esc(item.tipe)}</span>${esc(item.nama)}`;
    li.addEventListener("mousedown", (e) => {
      e.preventDefault(); // jangan sampai input kehilangan fokus sebelum dipilih
      pilihHasil(item);
    });
    daftarSaran.append(li);
  });
  daftarSaran.hidden = false;
}

function tandaiSaran() {
  [...daftarSaran.children].forEach((li, i) => {
    li.classList.toggle("aktif", i === saranAktif);
  });
}

function pilihHasil(item) {
  const pusat = item.pusat();
  daftarSaran.hidden = true;
  inputCari.value = item.nama;
  peta.flyTo(pusat, 17, { duration: 1.1 });
  peta.once("moveend", () => item.buka());
}

inputCari.addEventListener("input", () => tampilkanSaran(inputCari.value));
inputCari.addEventListener("focus", () => tampilkanSaran(inputCari.value));
inputCari.addEventListener("blur", () => {
  // tutup daftar saran setelah klik selesai diproses
  setTimeout(() => (daftarSaran.hidden = true), 120);
});
inputCari.addEventListener("keydown", (e) => {
  if (daftarSaran.hidden) return;
  if (e.key === "ArrowDown") {
    e.preventDefault();
    saranAktif = Math.min(saranAktif + 1, hasilCari.length - 1);
    tandaiSaran();
  } else if (e.key === "ArrowUp") {
    e.preventDefault();
    saranAktif = Math.max(saranAktif - 1, 0);
    tandaiSaran();
  } else if (e.key === "Enter" && saranAktif >= 0) {
    e.preventDefault();
    pilihHasil(hasilCari[saranAktif]);
  } else if (e.key === "Escape") {
    daftarSaran.hidden = true;
  }
});

// --------------------------------------------------------------------------
// 9. Tombol kembali + lipat panel
// --------------------------------------------------------------------------
document.getElementById("tombol-kembali").addEventListener("click", () => {
  if (batasStudi) peta.fitBounds(batasStudi, { padding: [12, 12] });
});

const panel = document.getElementById("panel");
const tombolPanel = document.getElementById("tombol-panel");

function aturPanel(terbuka) {
  panel.classList.toggle("tertutup", !terbuka);
  tombolPanel.setAttribute("aria-expanded", String(terbuka));
}

tombolPanel.addEventListener("click", () => {
  aturPanel(panel.classList.contains("tertutup"));
});

// Di layar ponsel panel dimulai dalam keadaan terlipat agar peta terlihat.
if (window.innerWidth <= 700) aturPanel(false);

// --------------------------------------------------------------------------
// 10. Opsional: klik peta -> halte terdekat (jarak GARIS LURUS)
// --------------------------------------------------------------------------
let garisTerdekat = null;

peta.on("click", (e) => {
  if (!titikHalte || !titikHalte.features.length) return;

  const titikKlik = turf.point([e.latlng.lng, e.latlng.lat]);
  const terdekat = turf.nearestPoint(titikHalte, titikKlik);
  const jarak = turf.distance(titikKlik, terdekat, { units: "meters" });

  let status = "Blindspot > 800 m";
  let warna = STATUS_KAMPUS.blindspot.warna;
  if (jarak <= 400) {
    status = "Terlayani ≤ 400 m";
    warna = STATUS_KAMPUS.terlayani_400.warna;
  } else if (jarak <= 800) {
    status = "Terlayani 400–800 m";
    warna = STATUS_KAMPUS.terlayani_800.warna;
  }

  if (garisTerdekat) peta.removeLayer(garisTerdekat);
  const koordinatHalte = [
    terdekat.geometry.coordinates[1],
    terdekat.geometry.coordinates[0],
  ];
  garisTerdekat = L.polyline([e.latlng, koordinatHalte], {
    color: warna,
    weight: 2,
    dashArray: "5 5",
  }).addTo(peta);

  L.popup()
    .setLatLng(e.latlng)
    .setContent(
      `<strong>Jarak ke halte terdekat</strong><br>` +
        `${esc(terdekat.properties.nama || "Tanpa nama")}: ` +
        `<strong>${angka.format(jarak)} m</strong><br>` +
        `Status: <span style="color:${warna}">${status}</span><br>` +
        `<em>Dihitung garis lurus, bukan rute jalan kaki.</em>`
    )
    .openOn(peta);
});

// --------------------------------------------------------------------------
// 11. Jalankan
// --------------------------------------------------------------------------
muatSemua();
