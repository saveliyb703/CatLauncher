use directories::BaseDirs;
use eframe::egui;
use serde::Deserialize;
use std::{fs, path::PathBuf};

const MANIFEST: &str = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json";

#[derive(Clone, Deserialize)]
struct Version {
    id: String,
    #[serde(rename = "type")]
    kind: String,
    url: String,
    #[serde(default)]
    release_time: String,
}
#[derive(Deserialize)]
struct Manifest { versions: Vec<Version> }
#[derive(Deserialize)]
struct VersionInfo { downloads: Option<Downloads> }
#[derive(Deserialize)]
struct Downloads { client: Option<Download> }
#[derive(Deserialize)]
struct Download { url: String }

struct CatLauncher {
    versions: Vec<Version>,
    filtered: Vec<Version>,
    selected: Option<usize>,
    filter: String,
    search: String,
    status: String,
    minecraft_dir: PathBuf,
}
impl CatLauncher {
    fn new() -> Self {
        let minecraft_dir = BaseDirs::new().map(|d| d.home_dir().join("AppData/Roaming/.minecraft"))
            .unwrap_or_else(|| PathBuf::from(".minecraft"));
        let (versions, status) = match reqwest::blocking::get(MANIFEST).and_then(|r| r.error_for_status()).and_then(|r| r.json::<Manifest>()) {
            Ok(m) => (m.versions, "Каталог Mojang загружен".to_owned()),
            Err(e) => (vec![], format!("Не удалось загрузить каталог: {e}")),
        };
        Self { filtered: versions.clone(), versions, selected: None, filter: "all".into(), search: String::new(), status, minecraft_dir }
    }
    fn apply_filter(&mut self) {
        self.filtered = self.versions.iter().filter(|v| {
            (self.filter == "all" || v.kind == self.filter) &&
            v.id.to_lowercase().contains(&self.search.to_lowercase())
        }).cloned().collect();
        self.selected = None;
    }
    fn install_selected(&mut self) {
        let Some(i) = self.selected else { return };
        let v = self.filtered[i].clone();
        self.status = format!("Загрузка метаданных {}…", v.id);
        let result = (|| -> Result<(), Box<dyn std::error::Error>> {
            let info: VersionInfo = reqwest::blocking::get(&v.url)?.error_for_status()?.json()?;
            let dir = self.minecraft_dir.join("versions").join(&v.id);
            fs::create_dir_all(&dir)?;
            let json = serde_json::to_vec_pretty(&info)?;
            fs::write(dir.join(format!("{}.json", v.id)), json)?;
            if let Some(client) = info.downloads.and_then(|d| d.client) {
                let bytes = reqwest::blocking::get(client.url)?.error_for_status()?.bytes()?;
                fs::write(dir.join(format!("{}.jar", v.id)), &bytes)?;
            }
            Ok(())
        })();
        self.status = match result {
            Ok(()) => format!("Метаданные и клиентский файл {} загружены. Полная установка библиотек и ресурсов ещё в разработке.", v.id),
            Err(e) => format!("Ошибка установки {}: {e}", v.id),
        };
    }
}
impl eframe::App for CatLauncher {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        egui::SidePanel::left("sidebar").exact_width(205.0).frame(egui::Frame::default().fill(egui::Color32::from_rgb(15, 19, 34)).inner_margin(20.0)).show(ctx, |ui| {
            ui.add_space(12.0);
            ui.heading(egui::RichText::new("CAT").color(egui::Color32::from_rgb(167, 139, 250)).size(30.0).strong());
            ui.label(egui::RichText::new("LAUNCHER").color(egui::Color32::WHITE).strong());
            ui.add_space(38.0);
            ui.label(egui::RichText::new("БИБЛИОТЕКА").color(egui::Color32::GRAY).strong());
            ui.add_space(12.0);
            ui.label("▦  Версии Minecraft");
            ui.add_space(24.0);
            ui.label(egui::RichText::new("RUST EDITION").color(egui::Color32::from_rgb(167,139,250)));
            ui.label(egui::RichText::new("Windows 10 / 11").color(egui::Color32::GRAY).small());
        });
        egui::CentralPanel::default().frame(egui::Frame::default().fill(egui::Color32::from_rgb(10, 14, 26)).inner_margin(24.0)).show(ctx, |ui| {
            ui.heading(egui::RichText::new("Библиотека Minecraft").size(27.0).color(egui::Color32::WHITE));
            ui.label(egui::RichText::new("Официальный каталог версий • CatLauncher на Rust").color(egui::Color32::from_rgb(150,160,185)));
            ui.add_space(18.0);
            egui::Frame::group(ui.style()).fill(egui::Color32::from_rgb(20,27,45)).show(ui, |ui| {
                ui.label(egui::RichText::new("ТВОЯ ИГРА. ТВОИ ПРАВИЛА.").color(egui::Color32::from_rgb(167,139,250)).strong());
                ui.heading("Все версии Minecraft в одном месте");
                ui.label("Релизы, снапшоты, Beta и Alpha из каталога Mojang.");
            });
            ui.add_space(14.0);
            let mut changed = false;
            ui.horizontal(|ui| {
                ui.label("Поиск:");
                changed |= ui.text_edit_singleline(&mut self.search).changed();
            });
            ui.horizontal(|ui| {
                for (key, title) in [("all","Все"),("release","Release"),("snapshot","Snapshot"),("old_beta","Beta"),("old_alpha","Alpha")] {
                    if ui.selectable_label(self.filter == key, title).clicked() { self.filter = key.into(); changed = true; }
                }
            });
            if changed { self.apply_filter(); }
            ui.add_space(8.0);
            ui.columns([1.5, 1.0], |cols| {
                cols[0].heading(format!("Доступные версии ({})", self.filtered.len()));
                egui::ScrollArea::vertical().max_height(390.0).show(&mut cols[0], |ui| {
                    for (i, v) in self.filtered.iter().enumerate() {
                        let label = format!("{}     {}", v.id, v.kind);
                        if ui.selectable_label(self.selected == Some(i), label).clicked() { self.selected = Some(i); }
                    }
                });
                cols[1].heading("Выбранная версия");
                if let Some(i) = self.selected {
                    let v = &self.filtered[i];
                    cols[1].label(egui::RichText::new(&v.id).size(24.0).strong());
                    cols[1].label(format!("Тип: {}", v.kind));
                    cols[1].label(format!("Дата: {}", v.release_time));
                    cols[1].add_space(20.0);
                    if cols[1].button("Загрузить файлы версии").clicked() { self.install_selected(); }
                    cols[1].add_space(8.0);
                    cols[1].label("Полный игровой запуск, авторизация Microsoft, библиотеки и assets пока не реализованы.");
                } else { cols[1].label("Выбери версию из списка."); }
            });
            ui.add_space(12.0);
            ui.separator();
            ui.label(egui::RichText::new(&self.status).color(egui::Color32::from_rgb(167,139,250)));
        });
    }
}
fn main() -> eframe::Result<()> {
    let options = eframe::NativeOptions { viewport: egui::ViewportBuilder::default().with_inner_size([1120.0, 720.0]).with_min_inner_size([900.0, 600.0]), ..Default::default() };
    eframe::run_native("CatLauncher", options, Box::new(|_cc| Ok(Box::new(CatLauncher::new()))))
}
