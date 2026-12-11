#!/usr/bin/env python3
"""MoserStrap: a small Tkinter editor for Roblox ClientAppSettings.json."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import tempfile
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any


APP_NAME = "MoserStrap"
BACKUP_DIR = Path.home() / ".moserstrap" / "backups"


@dataclass(frozen=True)
class Flag:
    default: Any
    category: str
    description: str


FLAGS: dict[str, Flag] = {
    "DFIntTaskSchedulerTargetFps": Flag(240, "FPS", "Define o limite de FPS solicitado."),
    "DFIntTaskSchedulerTargetFps2": Flag(240, "FPS", "Limite secundário de FPS."),
    "DFIntTaskSchedulerAutoThreadLimit": Flag(8, "FPS", "Limite de threads automáticas."),
    "DFIntTaskSchedulerThreadYieldMethod": Flag(2, "FPS", "Método de yield do scheduler."),
    "FFlagDebugDisplayFPS": Flag(False, "FPS", "Exibe o contador de FPS."),
    "FIntDebugFRMQualityLevelOverride": Flag(0, "Gráficos", "Override de qualidade gráfica (0–21)."),
    "DFIntDebugFRMQualityLevelOverride": Flag(0, "Gráficos", "Override de qualidade gráfica."),
    "DFIntInterpolationFactor": Flag(1, "Gráficos", "Fator de interpolação de rendering."),
    "DFIntFRMMinMs": Flag(0, "Gráficos", "Tempo mínimo de frame em milissegundos."),
    "DFIntTextureQualityOverride": Flag(0, "Gráficos", "Override de qualidade de textura."),
    "DFFlagTextureQualityOverrideEnabled": Flag(True, "Gráficos", "Ativa o override de textura."),
    "FIntRenderShadowIntensity": Flag(0, "Gráficos", "Intensidade das sombras."),
    "FIntShadowMapBias": Flag(0, "Gráficos", "Bias do shadow map."),
    "FIntTerrainArraySliceSize": Flag(32, "Gráficos", "Tamanho do slice do array de terreno."),
    "FFlagDisablePostFx": Flag(False, "Gráficos", "Desativa efeitos de pós-processamento."),
    "FFlagDisablePostFxSSAO": Flag(False, "Gráficos", "Desativa oclusão ambiente."),
    "FFlagDisablePostFxBloom": Flag(False, "Gráficos", "Desativa Bloom."),
    "FFlagDisablePostFxToneMap": Flag(False, "Gráficos", "Desativa Tone Mapping."),
    "FFlagDisableVignette": Flag(False, "Gráficos", "Desativa vinheta."),
    "FIntCameraMaxZoomDistance": Flag(10000, "Câmera", "Distância máxima de zoom."),
    "FIntCameraMinZoomDistance": Flag(0, "Câmera", "Distância mínima de zoom."),
    "FFlagDisableInGameMusic": Flag(False, "Áudio", "Desativa música do menu."),
    "DFIntAudioMaxOutputChannelCount": Flag(2, "Áudio", "Número máximo de canais de saída."),
    "FFlagEnableSoundServiceRespeaker": Flag(True, "Áudio", "Ativa o re-speaker do SoundService."),
    "DFIntPhysicsSenderRate": Flag(60, "Física", "Taxa de envio de física."),
    "DFIntPhysicsSteppedMethod": Flag(2, "Física", "Método de stepping da física."),
    "DFIntPhysicsClientNetworkSendRate": Flag(60, "Física", "Taxa de envio de física do cliente."),
    "DFIntPhysicsServerNetworkSendRate": Flag(60, "Física", "Taxa de envio de física do servidor."),
    "DFIntMaxFrameBufferSize": Flag(4, "Física", "Tamanho máximo do buffer de frames."),
    "FFlagDebugGraphicsPreferD3D11": Flag(True, "Renderização", "Prefere DirectX 11 no Windows."),
    "FFlagDebugGraphicsPreferVulkan": Flag(False, "Renderização", "Prefere Vulkan quando compatível."),
    "FFlagDebugGraphicsPreferD3D11FL10": Flag(False, "Renderização", "Prefere DirectX 11 Feature Level 10."),
    "FFlagDebugGraphicsPreferD3D11FL10_1": Flag(False, "Renderização", "Prefere DirectX 11 Feature Level 10.1."),
    "FFlagDebugGraphicsPreferMetal": Flag(False, "Renderização", "Prefere Metal no macOS."),
    "FFlagDebugGraphicsDisableDirect3D11": Flag(False, "Renderização", "Desativa DirectX 11."),
    "FIntRenderShadowmapBias": Flag(0, "Renderização", "Bias do shadowmap."),
    "FFlagEnableLightweightShadows": Flag(False, "Renderização", "Ativa sombras leves."),
    "FFlagDebugRenderForceTechnologyVoxel": Flag(False, "Renderização", "Força tecnologia Voxel."),
    "DFIntStreamingMinRadius": Flag(128, "Streaming", "Raio mínimo de streaming."),
    "DFIntStreamingTargetRadius": Flag(256, "Streaming", "Raio alvo de streaming."),
    "DFIntMaxPhysicsQueueSize": Flag(10, "Streaming", "Tamanho máximo da fila de física."),
    "FFlagEnableInGameMenuControls": Flag(True, "Interface", "Ativa controles no menu in-game."),
    "FFlagEnableInGameMenuModernization": Flag(True, "Interface", "Ativa menu in-game modernizado."),
    "FFlagNewInGameMenu": Flag(True, "Interface", "Ativa o novo design do menu."),
    "FFlagDisableInGameMenuBackground": Flag(False, "Interface", "Desativa o fundo do menu."),
    "FFlagDebugEnableDPIOverrides": Flag(False, "Interface", "Ativa overrides de DPI."),
    "FIntFontFaceWeightScale": Flag(1, "Interface", "Escala de peso da fonte."),
    "FFlagDebugDisableTelemetryEphemeralCounter": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryEphemeralStat": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryEventIngest": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryPoint": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryV2Counter": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryV2Event": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryV2Stat": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryV2Web": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryEventIngestAccount": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryEventIngestClient": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDebugDisableTelemetryEventIngestGame": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagDisableRobloxTelemetry": Flag(True, "Privacidade", "Flag de telemetria (pode ser ignorada pelo cliente)."),
    "FFlagAdServiceEnabled": Flag(False, "Privacidade", "Flag de anúncios (pode ser ignorada pelo cliente)."),
    "FFlagDisableVRTrackers": Flag(True, "Privacidade", "Flag de rastreamento de VR (pode ser ignorada pelo cliente)."),
    "FFlagNetworkUseUnreliableRemoteEvents": Flag(True, "Rede", "Flag de rede (pode ser ignorada pelo cliente)."),
    "DFIntConnectionMTUSize": Flag(1400, "Rede", "Tamanho MTU da conexão."),
    "FFlagOptimizeNetwork": Flag(True, "Rede", "Flag de otimização de rede."),
    "DFIntRakNetResendBufferArrayLength": Flag(128, "Rede", "Tamanho do buffer de reenvio RakNet."),
    "DFIntRakNetNakResendTimeoutMs": Flag(15, "Rede", "Timeout de reenvio NAK em ms."),
    "DFIntRakNetDatagramSocketReceiveBuffer": Flag(2097152, "Rede", "Buffer de recebimento do socket."),
    "DFIntRakNetDatagramSocketSendBuffer": Flag(2097152, "Rede", "Buffer de envio do socket."),
    "DFIntRakNetMtuValue": Flag(1400, "Rede", "Valor MTU do RakNet."),
    "DFIntConnectionPingIntervalMs": Flag(100, "Rede", "Intervalo de ping em ms."),
    "DFIntRakNetIncomingConnectionsMax": Flag(32, "Rede", "Máximo de conexões recebidas."),
    "FFlagStudioUseNewColorDialog": Flag(False, "Studio", "Novo diálogo de cores do Studio."),
    "FFlagStudioMessengerBarOnGameStart": Flag(True, "Studio", "Barra de mensagens ao iniciar jogo."),
    "FFlagDebugDisplayRibbonBar": Flag(False, "Studio", "Exibe a Ribbon Bar de debug."),
    "FFlagStudioEnablePluginCommandBar": Flag(False, "Studio", "Ativa barra de comandos de plugins."),
    "DFIntAudioPlaybackRate": Flag(1, "Áudio", "Taxa de reprodução de áudio."),
}

PRESETS: dict[str, dict[str, Any]] = {
    "Desempenho": {
        "DFIntTaskSchedulerTargetFps": 240,
        "DFIntTaskSchedulerTargetFps2": 240,
        "DFIntTaskSchedulerAutoThreadLimit": 8,
        "DFIntTextureQualityOverride": 0,
        "DFFlagTextureQualityOverrideEnabled": True,
        "FIntRenderShadowIntensity": 0,
        "FIntShadowMapBias": 0,
        "FFlagDisablePostFx": True,
        "FFlagDisablePostFxSSAO": True,
        "FFlagDisablePostFxBloom": True,
        "FFlagDisablePostFxToneMap": True,
        "FFlagDisableVignette": True,
        "FFlagDebugDisableTelemetryEphemeralCounter": True,
        "FFlagDebugDisableTelemetryEphemeralStat": True,
        "FFlagDebugDisableTelemetryEventIngest": True,
        "FFlagDebugDisableTelemetryPoint": True,
        "FFlagDebugDisableTelemetryV2Counter": True,
        "FFlagDebugDisableTelemetryV2Event": True,
        "FFlagDebugDisableTelemetryV2Stat": True,
        "FFlagDebugDisableTelemetryV2Web": True,
        "FFlagDebugDisableTelemetryEventIngestAccount": True,
        "FFlagDebugDisableTelemetryEventIngestClient": True,
        "FFlagDebugDisableTelemetryEventIngestGame": True,
        "FFlagAdServiceEnabled": False,
        "FFlagDisableRobloxTelemetry": True,
    },
    "FPS e contador": {
        "DFIntTaskSchedulerTargetFps": 240,
        "FFlagDebugDisplayFPS": True,
    },
    "Gráficos padrão": {
        "DFIntTextureQualityOverride": 3,
        "DFFlagTextureQualityOverrideEnabled": True,
        "FIntRenderShadowIntensity": 2,
        "FFlagDisablePostFx": False,
        "FFlagDisablePostFxSSAO": False,
        "FFlagDisablePostFxBloom": False,
        "FFlagDisablePostFxToneMap": False,
        "FFlagDisableVignette": False,
    },
    "Zero Telemetry": {
        "FFlagDebugDisableTelemetryEphemeralCounter": True,
        "FFlagDebugDisableTelemetryEphemeralStat": True,
        "FFlagDebugDisableTelemetryEventIngest": True,
        "FFlagDebugDisableTelemetryPoint": True,
        "FFlagDebugDisableTelemetryV2Counter": True,
        "FFlagDebugDisableTelemetryV2Event": True,
        "FFlagDebugDisableTelemetryV2Stat": True,
        "FFlagDebugDisableTelemetryV2Web": True,
        "FFlagDebugDisableTelemetryEventIngestAccount": True,
        "FFlagDebugDisableTelemetryEventIngestClient": True,
        "FFlagDebugDisableTelemetryEventIngestGame": True,
        "FFlagAdServiceEnabled": False,
        "FFlagDisableRobloxTelemetry": True,
    },
    "Minimal": {
        "DFIntTaskSchedulerTargetFps": 240,
        "DFIntTextureQualityOverride": 0,
        "DFFlagTextureQualityOverrideEnabled": True,
        "FIntRenderShadowIntensity": 0,
        "FFlagDisablePostFx": True,
        "FFlagDisablePostFxSSAO": True,
        "FFlagDisablePostFxBloom": True,
        "FFlagDisablePostFxToneMap": True,
        "FFlagDisableVignette": True,
        "FFlagDisableInGameMusic": True,
        "FFlagDisableInGameMenuBackground": True,
        "FFlagEnableLightweightShadows": True,
    },
    "Desenvolvedor": {
        "DFIntTaskSchedulerTargetFps": 240,
        "FFlagDebugDisplayFPS": True,
        "FFlagEnableInGameMenuControls": True,
        "FFlagEnableInGameMenuModernization": True,
        "FIntCameraMaxZoomDistance": 10000,
        "FIntCameraMinZoomDistance": 0,
    },
    "Áudio": {
        "DFIntAudioMaxOutputChannelCount": 2,
        "FFlagEnableSoundServiceRespeaker": True,
    },
    "Rede": {
        "DFIntConnectionMTUSize": 1400,
        "FFlagOptimizeNetwork": True,
        "DFIntRakNetResendBufferArrayLength": 128,
        "DFIntRakNetNakResendTimeoutMs": 15,
        "DFIntRakNetDatagramSocketReceiveBuffer": 2097152,
        "DFIntRakNetDatagramSocketSendBuffer": 2097152,
        "DFIntRakNetMtuValue": 1400,
        "DFIntConnectionPingIntervalMs": 100,
        "FFlagNetworkUseUnreliableRemoteEvents": True,
    },
    "Limpar configurações": {},
}


def find_settings_file() -> Path | None:
    """Return a likely Roblox settings location, or None if it cannot be found."""
    system = platform.system()
    if system == "Windows":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if not local_app_data:
            return None
        versions = Path(local_app_data) / "Roblox" / "Versions"
    elif system == "Darwin":
        versions = Path.home() / "Library" / "Roblox" / "Versions"
    else:
        prefix = Path(os.environ.get("WINEPREFIX", Path.home() / ".wine"))
        user = os.environ.get("USER", Path.home().name)
        versions = (
            prefix / "drive_c" / "users" / user / "AppData" / "Local"
            / "Roblox" / "Versions"
        )
    if not versions.is_dir():
        return None
    version_dirs = [path for path in versions.iterdir() if path.is_dir() and not path.name.startswith(".")]
    if not version_dirs:
        return None
    latest = max(version_dirs, key=lambda path: path.stat().st_mtime)
    return latest / "ClientAppSettings.json"


def validate_flags(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict) or not all(isinstance(key, str) for key in data):
        raise ValueError("O JSON precisa ser um objeto com nomes de flags.")
    if not all(value is None or isinstance(value, (str, int, float, bool)) for value in data.values()):
        raise ValueError("Cada flag deve ter um valor simples: texto, número, booleano ou null.")
    return data


class FlagEngine:
    def __init__(self, settings_path: Path | None = None):
        self.settings_path = settings_path if settings_path is not None else find_settings_file()
        self.flags: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        self.flags = {}
        if self.settings_path and self.settings_path.is_file():
            try:
                self.flags = validate_flags(json.loads(self.settings_path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                raise ValueError(f"Não foi possível ler {self.settings_path}: {exc}") from exc

    def save(self) -> None:
        if not self.settings_path:
            raise OSError("Localize ou escolha o arquivo ClientAppSettings.json primeiro.")
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=self.settings_path.parent,
                delete=False, suffix=".tmp"
            ) as output:
                json.dump(self.flags, output, indent=2, ensure_ascii=False)
                output.write("\n")
                temp_path = Path(output.name)
            temp_path.replace(self.settings_path)
        finally:
            if temp_path and temp_path.exists():
                temp_path.unlink()

    def backup(self) -> Path | None:
        if not self.settings_path or not self.settings_path.is_file():
            return None
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        backup_path = BACKUP_DIR / f"ClientAppSettings_{stamp}.json"
        shutil.copy2(self.settings_path, backup_path)
        return backup_path

    def apply_preset(self, name: str) -> None:
        if name not in PRESETS:
            raise ValueError(f"Preset desconhecido: {name}")
        self.flags = dict(PRESETS[name])
        self.save()

    def set_flag(self, name: str, value: Any) -> None:
        if not name.strip():
            raise ValueError("O nome da flag não pode ficar vazio.")
        self.flags[name.strip()] = value
        self.save()

    def remove_flag(self, name: str) -> None:
        self.flags.pop(name, None)
        self.save()

    def restore(self, source: Path) -> None:
        data = validate_flags(json.loads(source.read_text(encoding="utf-8")))
        if not self.settings_path:
            raise OSError("Escolha o arquivo ClientAppSettings.json de destino primeiro.")
        self.flags = data
        self.save()


class MoserStrap(tk.Tk):
    BG = "#10111b"
    CARD = "#191b2b"
    FG = "#eff1f8"
    MUTED = "#a0a5bb"
    ACCENT = "#e94560"

    def __init__(self):
        super().__init__()
        self.title("MoserStrap — Roblox FastFlags")
        self.geometry("900x620")
        self.minsize(760, 500)
        self.configure(bg=self.BG)
        try:
            self.engine = FlagEngine()
        except ValueError as exc:
            messagebox.showerror("Arquivo inválido", str(exc))
            self.engine = FlagEngine(settings_path=None)
        self._style()
        self._build()
        self.refresh()

    def _style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=self.BG)
        style.configure("TLabel", background=self.BG, foreground=self.FG)
        style.configure("Muted.TLabel", foreground=self.MUTED)
        style.configure("TButton", padding=7)
        style.configure("TNotebook", background=self.BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8))
        style.configure(
            "Treeview", background=self.CARD, fieldbackground=self.CARD,
            foreground=self.FG, rowheight=27, borderwidth=0
        )
        style.configure("Treeview.Heading", background="#292c43", foreground=self.FG)
        style.map("Treeview", background=[("selected", "#393e67")])

    def _build(self) -> None:
        header = ttk.Frame(self, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="⚡ MoserStrap", font=("TkDefaultFont", 18, "bold")).pack(side="left")
        ttk.Button(header, text="Escolher arquivo…", command=self.choose_file).pack(side="right")

        self.path_label = ttk.Label(self, style="Muted.TLabel", padding=(18, 0, 18, 10))
        self.path_label.pack(fill="x")
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.home = ttk.Frame(self.notebook, padding=20)
        self.presets_tab = ttk.Frame(self.notebook, padding=20)
        self.flags_tab = ttk.Frame(self.notebook, padding=12)
        self.database_tab = ttk.Frame(self.notebook, padding=12)
        self.editor_tab = ttk.Frame(self.notebook, padding=20)
        self.backup_tab = ttk.Frame(self.notebook, padding=12)
        for frame, title in (
            (self.home, "Início"), (self.presets_tab, "Presets"),
            (self.flags_tab, "Flags"), (self.database_tab, "Banco de flags"),
            (self.editor_tab, "Editor"),
            (self.backup_tab, "Backups"),
        ):
            self.notebook.add(frame, text=title)
        self._build_home()
        self._build_presets()
        self._build_flags()
        self._build_database()
        self._build_editor()
        self._build_backups()

    def _build_home(self) -> None:
        ttk.Label(self.home, text="Gerencie suas configurações do Roblox", font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        ttk.Label(self.home, text="Edite ClientAppSettings.json, aplique presets e mantenha cópias de segurança.",
                  style="Muted.TLabel", wraplength=700).pack(anchor="w", pady=(8, 18))
        self.summary = ttk.Label(self.home, text="", font=("TkDefaultFont", 12))
        self.summary.pack(anchor="w", pady=(0, 18))
        ttk.Label(self.home, text="Aviso: FastFlags podem ser removidas, ignoradas ou alteradas pelo Roblox. "
                  "Este aplicativo não garante FPS, latência ou compatibilidade.",
                  style="Muted.TLabel", wraplength=700).pack(anchor="w")
        ttk.Button(self.home, text="Abrir pasta de backups", command=self.open_backups).pack(anchor="w", pady=18)

    def _build_presets(self) -> None:
        ttk.Label(self.presets_tab, text="Escolha um preset", font=("TkDefaultFont", 15, "bold")).pack(anchor="w")
        ttk.Label(self.presets_tab, text="Aplicar um preset substitui as flags atuais. Um backup é feito antes da alteração.",
                  style="Muted.TLabel", wraplength=700).pack(anchor="w", pady=(6, 14))
        for name, flags in PRESETS.items():
            row = ttk.Frame(self.presets_tab)
            row.pack(fill="x", pady=5)
            ttk.Label(row, text=f"{name} — {len(flags)} flags").pack(side="left")
            ttk.Button(row, text="Aplicar", command=lambda preset=name: self.apply_preset(preset)).pack(side="right")

    def _build_flags(self) -> None:
        toolbar = ttk.Frame(self.flags_tab)
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Label(toolbar, text="Flags configuradas", font=("TkDefaultFont", 14, "bold")).pack(side="left")
        ttk.Button(toolbar, text="Recarregar", command=self.reload).pack(side="right")
        ttk.Button(toolbar, text="Remover selecionada", command=self.remove_selected).pack(side="right", padx=6)
        self.tree = ttk.Treeview(self.flags_tab, columns=("name", "value", "type"), show="headings")
        for col, title, width in (("name", "Nome", 440), ("value", "Valor", 250), ("type", "Tipo", 100)):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w" if col == "name" else "center")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _event: self.edit_selected())

    def _build_database(self) -> None:
        toolbar = ttk.Frame(self.database_tab)
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Label(toolbar, text=f"Banco de flags ({len(FLAGS)})", font=("TkDefaultFont", 14, "bold")).pack(side="left")
        self.db_search = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.db_search, width=28)
        search.pack(side="right")
        search.bind("<KeyRelease>", lambda _event: self.refresh_database())
        self.db_tree = ttk.Treeview(self.database_tab, columns=("name", "category", "default", "description"), show="headings")
        for col, title, width in (
            ("name", "Nome", 300), ("category", "Categoria", 120),
            ("default", "Padrão", 90), ("description", "Descrição", 350),
        ):
            self.db_tree.heading(col, text=title)
            self.db_tree.column(col, width=width, anchor="w" if col in ("name", "description") else "center")
        self.db_tree.pack(fill="both", expand=True)
        self.db_tree.bind("<Double-1>", lambda _event: self.add_database_flag())
        ttk.Button(self.database_tab, text="Adicionar padrão às flags", command=self.add_database_flag).pack(anchor="e", pady=(8, 0))
        self.refresh_database()

    def refresh_database(self) -> None:
        self.db_tree.delete(*self.db_tree.get_children())
        query = self.db_search.get().casefold()
        for name, flag in sorted(FLAGS.items()):
            if query and query not in name.casefold() and query not in flag.description.casefold() and query not in flag.category.casefold():
                continue
            self.db_tree.insert("", "end", values=(name, flag.category, str(flag.default), flag.description))

    def add_database_flag(self) -> None:
        selected = self.db_tree.selection()
        if not selected:
            messagebox.showwarning("Seleção", "Selecione uma flag do banco primeiro.", parent=self)
            return
        name = self.db_tree.item(selected[0], "values")[0]
        self._run_action(lambda: self.engine.set_flag(name, FLAGS[name].default))

    def _build_editor(self) -> None:
        ttk.Label(self.editor_tab, text="Adicionar ou atualizar uma flag", font=("TkDefaultFont", 14, "bold")).pack(anchor="w")
        ttk.Label(self.editor_tab, text="Nome").pack(anchor="w", pady=(14, 3))
        self.name_entry = ttk.Entry(self.editor_tab)
        self.name_entry.pack(fill="x")
        ttk.Label(self.editor_tab, text="Valor").pack(anchor="w", pady=(12, 3))
        self.value_entry = ttk.Entry(self.editor_tab)
        self.value_entry.pack(fill="x")
        ttk.Label(self.editor_tab, text="Tipo do valor").pack(anchor="w", pady=(12, 3))
        self.type_var = tk.StringVar(value="Texto")
        ttk.Combobox(self.editor_tab, textvariable=self.type_var, values=("Texto", "Inteiro", "Decimal", "Booleano"),
                     state="readonly").pack(anchor="w")
        ttk.Button(self.editor_tab, text="Salvar flag", command=self.save_editor).pack(anchor="w", pady=16)

    def _build_backups(self) -> None:
        toolbar = ttk.Frame(self.backup_tab)
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Label(toolbar, text="Backups locais", font=("TkDefaultFont", 14, "bold")).pack(side="left")
        ttk.Button(toolbar, text="Restaurar selecionado", command=self.restore_selected).pack(side="right")
        ttk.Button(toolbar, text="Criar backup", command=self.create_backup).pack(side="right", padx=6)
        ttk.Button(toolbar, text="Importar JSON", command=self.import_json).pack(side="right", padx=6)
        ttk.Button(toolbar, text="Exportar JSON", command=self.export_json).pack(side="right", padx=6)
        self.backup_tree = ttk.Treeview(self.backup_tab, columns=("name", "date"), show="headings")
        self.backup_tree.heading("name", text="Arquivo")
        self.backup_tree.heading("date", text="Data")
        self.backup_tree.column("name", width=450)
        self.backup_tree.column("date", width=200, anchor="center")
        self.backup_tree.pack(fill="both", expand=True)

    def _run_action(self, action) -> bool:
        try:
            action()
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            messagebox.showerror("Erro", str(exc), parent=self)
            return False
        self.refresh()
        return True

    def choose_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Selecione ClientAppSettings.json",
            filetypes=(("Arquivo JSON", "*.json"), ("Todos os arquivos", "*.*")),
        )
        if not path:
            path = filedialog.asksaveasfilename(
                title="Criar ClientAppSettings.json",
                initialfile="ClientAppSettings.json",
                defaultextension=".json",
                filetypes=(("Arquivo JSON", "*.json"),),
            )
        if path:
            self.engine.settings_path = Path(path)
            self._run_action(self.engine.load)

    def apply_preset(self, name: str) -> None:
        if not self.engine.settings_path:
            messagebox.showwarning("Arquivo não selecionado", "Escolha o arquivo ClientAppSettings.json primeiro.", parent=self)
            return
        if not messagebox.askyesno("Aplicar preset", f"Aplicar “{name}”? As flags atuais serão substituídas.", parent=self):
            return
        def apply() -> None:
            self.engine.backup()
            self.engine.apply_preset(name)
        self._run_action(apply)

    def save_editor(self) -> None:
        name, raw, kind = self.name_entry.get().strip(), self.value_entry.get().strip(), self.type_var.get()
        try:
            if kind == "Booleano":
                if raw.lower() not in ("true", "false"):
                    raise ValueError("Use true ou false para um valor booleano.")
                value: Any = raw.lower() == "true"
            elif kind == "Inteiro":
                value = int(raw)
            elif kind == "Decimal":
                value = float(raw)
            else:
                value = raw
            self._run_action(lambda: self.engine.set_flag(name, value))
        except ValueError as exc:
            messagebox.showerror("Valor inválido", str(exc), parent=self)

    def edit_selected(self) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        name = self.tree.item(selected[0], "values")[0]
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, name)
        self.value_entry.delete(0, tk.END)
        self.value_entry.insert(0, str(self.engine.flags[name]))
        value = self.engine.flags[name]
        self.type_var.set("Booleano" if isinstance(value, bool) else "Inteiro" if isinstance(value, int) else
                          "Decimal" if isinstance(value, float) else "Texto")
        self.notebook.select(self.editor_tab)

    def remove_selected(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Seleção", "Selecione uma flag primeiro.", parent=self)
            return
        name = self.tree.item(selected[0], "values")[0]
        if messagebox.askyesno("Remover flag", f"Remover {name}?", parent=self):
            self._run_action(lambda: self.engine.remove_flag(name))

    def reload(self) -> None:
        self._run_action(self.engine.load)

    def create_backup(self) -> None:
        def create() -> None:
            if not self.engine.backup():
                raise OSError("Ainda não existe um arquivo de configurações para copiar.")
        if self._run_action(create):
            messagebox.showinfo("Backup", "Backup criado.", parent=self)

    def restore_selected(self) -> None:
        selected = self.backup_tree.selection()
        if not selected:
            messagebox.showwarning("Seleção", "Selecione um backup primeiro.", parent=self)
            return
        backup = BACKUP_DIR / self.backup_tree.item(selected[0], "values")[0]
        if messagebox.askyesno("Restaurar", f"Restaurar {backup.name}? As flags atuais serão substituídas.", parent=self):
            def restore() -> None:
                self.engine.backup()
                self.engine.restore(backup)
            self._run_action(restore)

    def export_json(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Exportar flags",
            defaultextension=".json",
            filetypes=(("Arquivo JSON", "*.json"),),
        )
        if not path:
            return
        try:
            Path(path).write_text(
                json.dumps(self.engine.flags, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        except OSError as exc:
            messagebox.showerror("Erro ao exportar", str(exc), parent=self)
            return
        messagebox.showinfo("Exportação", "JSON exportado com sucesso.", parent=self)

    def import_json(self) -> None:
        path = filedialog.askopenfilename(
            title="Importar flags",
            filetypes=(("Arquivo JSON", "*.json"),),
        )
        if not path:
            return
        try:
            imported = validate_flags(json.loads(Path(path).read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            messagebox.showerror("Erro ao importar", str(exc), parent=self)
            return
        if not self.engine.settings_path:
            messagebox.showwarning("Arquivo não selecionado", "Escolha o ClientAppSettings.json de destino primeiro.", parent=self)
            return
        def apply_import() -> None:
            self.engine.backup()
            self.engine.flags.update(imported)
            self.engine.save()
        self._run_action(apply_import)

    def open_backups(self) -> None:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        try:
            if platform.system() == "Windows":
                os.startfile(BACKUP_DIR)  # type: ignore[attr-defined]
            elif platform.system() == "Darwin":
                subprocess.run(["open", str(BACKUP_DIR)], check=True)
            else:
                subprocess.run(["xdg-open", str(BACKUP_DIR)], check=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            messagebox.showerror("Erro", f"Não foi possível abrir a pasta: {exc}", parent=self)

    def refresh(self) -> None:
        self.path_label.configure(text=f"Arquivo: {self.engine.settings_path or 'não localizado — escolha um arquivo'}")
        self.summary.configure(text=f"{len(self.engine.flags)} flags ativas  •  {len(PRESETS)} presets  •  "
                                   f"{len(list(BACKUP_DIR.glob('ClientAppSettings_*.json'))) if BACKUP_DIR.exists() else 0} backups")
        if hasattr(self, "tree"):
            self.tree.delete(*self.tree.get_children())
            for name, value in sorted(self.engine.flags.items()):
                self.tree.insert("", "end", values=(name, str(value), type(value).__name__))
        if hasattr(self, "db_tree"):
            self.refresh_database()
        if hasattr(self, "backup_tree"):
            self.backup_tree.delete(*self.backup_tree.get_children())
            if BACKUP_DIR.exists():
                for path in sorted(BACKUP_DIR.glob("ClientAppSettings_*.json"), reverse=True):
                    stamp = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                    self.backup_tree.insert("", "end", values=(path.name, stamp))


if __name__ == "__main__":
    MoserStrap().mainloop()
