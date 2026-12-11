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
    BG = "#0d1018"
    SURFACE = "#121722"
    CARD = "#171e2b"
    CARD_HOVER = "#1c2635"
    BORDER = "#273143"
    FG = "#edf2f8"
    MUTED = "#8995a8"
    ACCENT = "#54d6c3"
    ACCENT_DARK = "#163b3b"
    BLUE = "#76a9fa"
    PURPLE = "#b49aff"

    def __init__(self):
        super().__init__()
        self.title("MoserStrap — Roblox FastFlags")
        self.geometry("1120x760")
        self.minsize(900, 620)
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
        style.configure("Card.TFrame", background=self.CARD)
        style.configure("TLabel", background=self.BG, foreground=self.FG, font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=self.BG, foreground=self.MUTED, font=("Segoe UI", 9))
        style.configure("Card.TLabel", background=self.CARD, foreground=self.FG)
        style.configure("CardMuted.TLabel", background=self.CARD, foreground=self.MUTED)
        style.configure("PageTitle.TLabel", background=self.BG, foreground=self.FG, font=("Segoe UI", 20, "bold"))
        style.configure("SectionTitle.TLabel", background=self.BG, foreground=self.FG, font=("Segoe UI", 13, "bold"))
        style.configure("TButton", padding=(10, 7), background=self.CARD_HOVER,
                        foreground=self.FG, borderwidth=0, font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", self.BORDER), ("pressed", self.ACCENT_DARK)])
        style.configure("Accent.TButton", padding=(12, 8), background=self.ACCENT_DARK,
                        foreground=self.ACCENT, borderwidth=0, font=("Segoe UI", 9, "bold"))
        style.map("Accent.TButton", background=[("active", "#205451")])
        style.configure("TEntry", fieldbackground="#10151f", foreground=self.FG,
                        insertcolor=self.FG, bordercolor=self.BORDER, padding=8)
        style.configure("TCombobox", fieldbackground="#10151f", foreground=self.FG,
                        background=self.CARD, arrowcolor=self.MUTED, padding=7)
        style.map("TCombobox", fieldbackground=[("readonly", "#10151f")],
                  foreground=[("readonly", self.FG)])
        style.configure(
            "Treeview", background=self.CARD, fieldbackground=self.CARD,
            foreground=self.FG, rowheight=31, borderwidth=0,
            font=("Segoe UI", 9)
        )
        style.configure("Treeview.Heading", background=self.SURFACE, foreground=self.MUTED,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#23403f")],
                  foreground=[("selected", self.FG)])

    def _build(self) -> None:
        top = tk.Frame(self, bg=self.SURFACE, height=76)
        top.pack(fill="x")
        top.pack_propagate(False)

        brand = tk.Frame(top, bg=self.SURFACE)
        brand.pack(side="left", padx=22, pady=12)
        mark = tk.Frame(brand, bg=self.ACCENT_DARK, width=42, height=42)
        mark.pack(side="left", padx=(0, 12))
        mark.pack_propagate(False)
        tk.Label(mark, text="M", bg=self.ACCENT_DARK, fg=self.ACCENT,
                 font=("Segoe UI", 20, "bold")).place(relx=.5, rely=.5, anchor="center")
        brand_text = tk.Frame(brand, bg=self.SURFACE)
        brand_text.pack(side="left")
        tk.Label(brand_text, text="MOSERSTRAP", bg=self.SURFACE, fg=self.FG,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(brand_text, text="FASTFLAGS CONTROL CENTER", bg=self.SURFACE, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(2, 0))

        self.header_status = tk.Label(top, text="", bg=self.SURFACE, fg=self.MUTED,
                                      font=("Segoe UI", 9))
        self.header_status.pack(side="right", padx=(8, 20))
        ttk.Button(top, text="Escolher arquivo", style="Accent.TButton",
                   command=self.choose_file).pack(side="right", pady=17)
        tk.Frame(self, bg=self.BORDER, height=1).pack(fill="x")

        body = tk.Frame(self, bg=self.BG)
        body.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(body, bg=self.SURFACE, width=218)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="WORKSPACE", bg=self.SURFACE, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=19, pady=(24, 10))

        self.page_host = tk.Frame(body, bg=self.BG)
        self.page_host.pack(side="left", fill="both", expand=True)
        self.pages: dict[str, tk.Frame] = {}
        self.nav_buttons: dict[str, tk.Button] = {}

        page_definitions = (
            ("home", "Overview", "⌂"),
            ("presets", "Presets", "▤"),
            ("flags", "Active Flags", "⚑"),
            ("database", "Flag Library", "▦"),
            ("editor", "Manual Editor", "✎"),
            ("backups", "Backups & JSON", "◫"),
        )
        self.page_titles = {
            "home": "Overview",
            "presets": "Presets",
            "flags": "Active Flags",
            "database": "Flag Library",
            "editor": "Manual Editor",
            "backups": "Backups & JSON",
        }
        for key, label, icon in page_definitions:
            button = tk.Button(
                self.sidebar, text=f"  {icon}     {label}", anchor="w",
                command=lambda page=key: self.show_page(page),
                bg=self.SURFACE, fg=self.MUTED, activebackground=self.CARD_HOVER,
                activeforeground=self.FG, relief="flat", borderwidth=0,
                font=("Segoe UI", 10), padx=13, pady=11, cursor="hand2",
            )
            button.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = button

        side_bottom = tk.Frame(self.sidebar, bg=self.SURFACE)
        side_bottom.pack(side="bottom", fill="x", padx=17, pady=17)
        tk.Frame(side_bottom, bg=self.BORDER, height=1).pack(fill="x", pady=(0, 13))
        tk.Label(side_bottom, text="LOCAL CONFIGURATION", bg=self.SURFACE, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.sidebar_path = tk.Label(
            side_bottom, text="", bg=self.SURFACE, fg=self.FG,
            font=("Segoe UI", 8), justify="left", anchor="w", wraplength=175,
        )
        self.sidebar_path.pack(fill="x", pady=(5, 0))
        tk.Label(side_bottom, text="MoserStrap  •  v3.0", bg=self.SURFACE, fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(14, 0))

        content = tk.Frame(self.page_host, bg=self.BG)
        content.pack(fill="both", expand=True, padx=27, pady=(19, 20))
        self.page_heading = tk.Label(content, text="", bg=self.BG, fg=self.FG,
                                     font=("Segoe UI", 18, "bold"), anchor="w")
        self.page_heading.pack(fill="x", pady=(0, 16))
        self.page_stack = tk.Frame(content, bg=self.BG)
        self.page_stack.pack(fill="both", expand=True)

        self.home = tk.Frame(self.page_stack, bg=self.BG)
        self.presets_tab = ttk.Frame(self.page_stack, padding=4)
        self.flags_tab = ttk.Frame(self.page_stack, padding=2)
        self.database_tab = ttk.Frame(self.page_stack, padding=2)
        self.editor_tab = ttk.Frame(self.page_stack, padding=4)
        self.backup_tab = ttk.Frame(self.page_stack, padding=2)
        self.pages = {
            "home": self.home,
            "presets": self.presets_tab,
            "flags": self.flags_tab,
            "database": self.database_tab,
            "editor": self.editor_tab,
            "backups": self.backup_tab,
        }
        for frame in self.pages.values():
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._build_home()
        self._build_presets()
        self._build_flags()
        self._build_database()
        self._build_editor()
        self._build_backups()
        self.show_page("home")

    def show_page(self, name: str) -> None:
        self.pages[name].lift()
        self.page_heading.configure(text=self.page_titles[name])
        for key, button in self.nav_buttons.items():
            active = key == name
            button.configure(
                bg=self.ACCENT_DARK if active else self.SURFACE,
                fg=self.ACCENT if active else self.MUTED,
                activebackground=self.CARD_HOVER,
            )

    def _build_home(self) -> None:
        intro = tk.Frame(self.home, bg=self.BG)
        intro.pack(fill="x", pady=(0, 19))
        tk.Label(intro, text="Your Roblox setup, at a glance.", bg=self.BG, fg=self.FG,
                 font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(intro, text="Manage client flags, presets and local configuration from one place.",
                 bg=self.BG, fg=self.MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 0))

        cards = tk.Frame(self.home, bg=self.BG)
        cards.pack(fill="x", pady=(0, 18))
        self.metric_values: dict[str, tk.Label] = {}
        metrics = (
            ("ACTIVE FLAGS", "0", "Current client settings", self.ACCENT),
            ("PRESETS", str(len(PRESETS)), "Ready-to-apply profiles", self.BLUE),
            ("FLAG LIBRARY", str(len(FLAGS)), "Known flag definitions", self.PURPLE),
            ("BACKUPS", "0", "Local restore points", "#f0b35d"),
        )
        for index, (title, value, caption, color) in enumerate(metrics):
            card = tk.Frame(cards, bg=self.CARD, padx=16, pady=14,
                            highlightbackground=self.BORDER, highlightthickness=1)
            card.grid(row=0, column=index, padx=(0 if index == 0 else 8, 0), sticky="nsew")
            cards.columnconfigure(index, weight=1, uniform="metric")
            tk.Label(card, text=title, bg=self.CARD, fg=self.MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            value_label = tk.Label(card, text=value, bg=self.CARD, fg=color,
                                   font=("Segoe UI", 23, "bold"))
            value_label.pack(anchor="w", pady=(7, 0))
            self.metric_values[title] = value_label
            tk.Label(card, text=caption, bg=self.CARD, fg=self.MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 0))

        action_header = tk.Frame(self.home, bg=self.BG)
        action_header.pack(fill="x", pady=(3, 10))
        tk.Label(action_header, text="Quick actions", bg=self.BG, fg=self.FG,
                 font=("Segoe UI", 13, "bold")).pack(side="left")
        ttk.Button(action_header, text="Browse presets", style="Accent.TButton",
                   command=lambda: self.show_page("presets")).pack(side="right")
        actions = tk.Frame(self.home, bg=self.BG)
        actions.pack(fill="x", pady=(0, 17))
        for label, detail, preset, color in (
            ("Performance", "Lower graphics profile", "Desempenho", self.ACCENT),
            ("FPS overlay", "Show frame-rate counter", "FPS e contador", self.BLUE),
            ("Privacy", "Telemetry-related flags", "Zero Telemetry", self.PURPLE),
        ):
            tile = tk.Frame(actions, bg=self.CARD, padx=14, pady=12,
                            highlightbackground=self.BORDER, highlightthickness=1,
                            cursor="hand2")
            tile.pack(side="left", fill="x", expand=True, padx=(0, 8))
            tk.Label(tile, text=label, bg=self.CARD, fg=color,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w")
            tk.Label(tile, text=detail, bg=self.CARD, fg=self.MUTED,
                     font=("Segoe UI", 8)).pack(anchor="w", pady=(4, 0))
            for widget in (tile, *tile.winfo_children()):
                widget.bind("<Button-1>", lambda _event, name=preset: self.apply_preset(name))

        lower = tk.Frame(self.home, bg=self.BG)
        lower.pack(fill="both", expand=True)
        preview_card = tk.Frame(lower, bg=self.CARD, padx=14, pady=12,
                                highlightbackground=self.BORDER, highlightthickness=1)
        preview_card.pack(side="left", fill="both", expand=True, padx=(0, 9))
        preview_head = tk.Frame(preview_card, bg=self.CARD)
        preview_head.pack(fill="x", pady=(0, 8))
        tk.Label(preview_head, text="Current flags", bg=self.CARD, fg=self.FG,
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        ttk.Button(preview_head, text="View all", command=lambda: self.show_page("flags")).pack(side="right")
        self.home_preview = tk.Text(
            preview_card, height=7, bg="#10151f", fg="#b8d9d2",
            insertbackground=self.FG, selectbackground=self.ACCENT_DARK,
            relief="flat", borderwidth=0, font=("Cascadia Mono", 9),
            wrap="none", padx=10, pady=9,
        )
        self.home_preview.pack(fill="both", expand=True)
        self.home_preview.configure(state="disabled")

        note = tk.Frame(lower, bg=self.CARD, width=210, padx=14, pady=13,
                        highlightbackground=self.BORDER, highlightthickness=1)
        note.pack(side="left", fill="y")
        note.pack_propagate(False)
        tk.Label(note, text="CLIENT SETTINGS", bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.connection_value = tk.Label(note, text="Not selected", bg=self.CARD, fg="#f0b35d",
                                         font=("Segoe UI", 12, "bold"))
        self.connection_value.pack(anchor="w", pady=(10, 3))
        tk.Label(note, text="FastFlags may be ignored or changed by Roblox. This app does not guarantee FPS or compatibility.",
                 bg=self.CARD, fg=self.MUTED, justify="left", wraplength=175,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 12))
        ttk.Button(note, text="Choose settings file", command=self.choose_file).pack(fill="x", pady=(0, 7))
        ttk.Button(note, text="Open backups", command=self.open_backups).pack(fill="x")

    def _build_presets(self) -> None:
        tk.Label(
            self.presets_tab,
            text="Choose a profile to quickly configure your client.",
            bg=self.BG, fg=self.MUTED, font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(0, 14))
        descriptions = {
            "Desempenho": "A lighter visual profile with performance-oriented settings.",
            "FPS e contador": "Set a frame target and enable the FPS overlay.",
            "Gráficos padrão": "Restore common graphics overrides to higher values.",
            "Zero Telemetry": "Set available telemetry-related flags.",
            "Minimal": "Reduce visual extras and menu decoration.",
            "Desenvolvedor": "Enable the FPS overlay and extra menu controls.",
            "Áudio": "Configure the available audio options.",
            "Rede": "Apply network-related client settings.",
            "Limpar configurações": "Remove all configured flags from this file.",
        }
        grid = tk.Frame(self.presets_tab, bg=self.BG)
        grid.pack(fill="both", expand=True)
        for index, (name, flags) in enumerate(PRESETS.items()):
            row, column = divmod(index, 3)
            card = tk.Frame(
                grid, bg=self.CARD, padx=14, pady=14,
                highlightbackground=self.BORDER, highlightthickness=1,
            )
            card.grid(row=row, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0),
                      pady=(0, 8))
            grid.columnconfigure(column, weight=1, uniform="preset")
            grid.rowconfigure(row, weight=1, uniform="preset_row")
            head = tk.Frame(card, bg=self.CARD)
            head.pack(fill="x")
            tk.Label(head, text=name, bg=self.CARD, fg=self.FG,
                     font=("Segoe UI", 11, "bold")).pack(side="left")
            tk.Label(head, text=f"{len(flags)} flags", bg=self.ACCENT_DARK, fg=self.ACCENT,
                     padx=7, pady=3, font=("Segoe UI", 8, "bold")).pack(side="right")
            tk.Label(
                card, text=descriptions[name], bg=self.CARD, fg=self.MUTED,
                justify="left", anchor="nw", wraplength=210, height=3,
                font=("Segoe UI", 9),
            ).pack(fill="both", expand=True, pady=(11, 12))
            ttk.Button(
                card, text="Apply profile", style="Accent.TButton",
                command=lambda preset=name: self.apply_preset(preset),
            ).pack(anchor="w")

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
        self.show_page("editor")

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
        settings_path = self.engine.settings_path
        is_file = bool(settings_path and settings_path.is_file())
        backup_count = len(list(BACKUP_DIR.glob("ClientAppSettings_*.json"))) if BACKUP_DIR.exists() else 0
        self.header_status.configure(
            text="SETTINGS READY" if is_file else "NO SETTINGS FILE",
            fg=self.ACCENT if is_file else "#f0b35d",
        )
        self.sidebar_path.configure(
            text=str(settings_path) if settings_path else "Choose a ClientAppSettings.json file to get started."
        )
        if hasattr(self, "metric_values"):
            self.metric_values["ACTIVE FLAGS"].configure(text=str(len(self.engine.flags)))
            self.metric_values["BACKUPS"].configure(text=str(backup_count))
        if hasattr(self, "home_preview"):
            preview = json.dumps(self.engine.flags, indent=2, ensure_ascii=False) if self.engine.flags else (
                "// No flags configured yet.\n// Apply a preset or add a flag from the library."
            )
            self.home_preview.configure(state="normal")
            self.home_preview.delete("1.0", tk.END)
            self.home_preview.insert("1.0", preview)
            self.home_preview.configure(state="disabled")
        if hasattr(self, "connection_value"):
            self.connection_value.configure(
                text="File ready" if is_file else "Not selected",
                fg=self.ACCENT if is_file else "#f0b35d",
            )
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
