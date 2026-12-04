#!/usr/bin/env python3
"""Bootstrap draft SoftwareToolProfile (v0.1) files from Awesome-AECO data/catalog.json.

Uses deterministic rules over category, description, tags, and GitHub metadata to
pre-populate `data/profiles/<id>.json` files with `provenance.enrichment_source: "automated-repo"`.
Existing profiles are preserved unless `--overwrite` is passed.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path
from typing import Any

SCHEMA_URI = "https://awesome-aeco.org/schemas/tool/v0.1.json"
CONTEXT_URI = "https://awesome-aeco.org/schemas/context/v0.1.jsonld"

CATEGORY_DEFAULTS: dict[str, dict[str, Any]] = {
    "BIM (Building Information Modeling)": {
        "disciplines": ["cross-discipline"],
        "lifecycle_stages": ["concept-design", "detailed-design", "engineering", "construction"],
        "bim_dimensions": ["3D"],
    },
    "CAD (Computer-Aided Design)": {
        "disciplines": ["architecture", "cross-discipline"],
        "lifecycle_stages": ["concept-design", "detailed-design"],
        "bim_dimensions": ["2D", "3D"],
    },
    "Revit Plugins & Extensions": {
        "disciplines": ["architecture", "structural", "mep", "cross-discipline"],
        "lifecycle_stages": ["detailed-design", "engineering", "construction"],
        "bim_dimensions": ["3D"],
        "extends": [{"host": "Autodesk Revit", "versions": None}],
        "os": ["windows"],
        "form_factor": ["plugin"],
    },
    "Simulation & Analysis": {
        "disciplines": ["structural", "mep", "sustainability-energy"],
        "lifecycle_stages": ["concept-design", "detailed-design", "engineering"],
        "bim_dimensions": ["3D"],
    },
    "Energy & Sustainability": {
        "disciplines": ["sustainability-energy", "mep"],
        "lifecycle_stages": ["concept-design", "detailed-design", "operations"],
        "bim_dimensions": ["6D"],
    },
    "Parametric & Computational Design": {
        "disciplines": ["architecture", "structural"],
        "lifecycle_stages": ["concept-design", "detailed-design"],
        "bim_dimensions": ["3D"],
    },
    "IoT & Smart Buildings": {
        "disciplines": ["mep", "facility-management"],
        "lifecycle_stages": ["operations"],
        "bim_dimensions": ["7D"],
    },
    "Facility & Asset Management": {
        "disciplines": ["facility-management"],
        "lifecycle_stages": ["handover", "operations"],
        "bim_dimensions": ["7D"],
    },
    "Generative Design": {
        "disciplines": ["architecture", "cross-discipline"],
        "lifecycle_stages": ["planning", "concept-design"],
        "bim_dimensions": ["3D"],
    },
    "Construction Automation & Robotics": {
        "disciplines": ["construction-management"],
        "lifecycle_stages": ["construction"],
        "bim_dimensions": ["3D", "4D"],
    },
    "AI & Automation for AECO": {
        "disciplines": ["cross-discipline"],
        "lifecycle_stages": ["concept-design", "detailed-design", "construction", "operations"],
    },
    "Digital Twins": {
        "disciplines": ["facility-management", "cross-discipline"],
        "lifecycle_stages": ["handover", "operations"],
        "bim_dimensions": ["3D", "7D"],
    },
    "GIS & Mapping": {
        "disciplines": ["urban-gis", "civil-infrastructure"],
        "lifecycle_stages": ["planning", "concept-design", "operations"],
    },
    "Project Management & Scheduling": {
        "disciplines": ["construction-management"],
        "lifecycle_stages": ["planning", "procurement", "construction"],
        "bim_dimensions": ["4D"],
    },
    "Cost Estimation & Quantity Takeoff": {
        "disciplines": ["cost-management", "construction-management"],
        "lifecycle_stages": ["procurement", "construction"],
        "bim_dimensions": ["5D"],
    },
    "Sample Models & Datasets": {
        "disciplines": ["cross-discipline"],
        "form_factor": ["dataset"],
        "capabilities": ["sample-data"],
    },
}

FORMAT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("IFC4.3", re.compile(r"\bifc\s*4(?:\.|x)3\b", re.I)),
    ("IFC4", re.compile(r"\bifc\s*4\b", re.I)),
    ("IFC2x3", re.compile(r"\bifc\s*2x3\b", re.I)),
    ("IFC", re.compile(r"\bifc\b", re.I)),
    ("BCF", re.compile(r"\bbcf\b", re.I)),
    ("IDS", re.compile(r"\bids\b", re.I)),
    ("bSDD", re.compile(r"\bbsdd\b", re.I)),
    ("RVT", re.compile(r"\b(?:rvt|revit)\b", re.I)),
    ("DWG", re.compile(r"\bdwg\b", re.I)),
    ("DXF", re.compile(r"\bdxf\b", re.I)),
    ("3DM", re.compile(r"\b3dm\b", re.I)),
    ("STEP", re.compile(r"\bstep\b", re.I)),
    ("OBJ", re.compile(r"\bobj\b", re.I)),
    ("STL", re.compile(r"\bstl\b", re.I)),
    ("glTF", re.compile(r"\bgltf\b", re.I)),
    ("GLB", re.compile(r"\bglb\b", re.I)),
    ("CityGML", re.compile(r"\bcitygml\b", re.I)),
    ("CityJSON", re.compile(r"\bcityjson\b", re.I)),
    ("GeoJSON", re.compile(r"\bgeojson\b", re.I)),
    ("gbXML", re.compile(r"\bgbxml\b", re.I)),
    ("IDF", re.compile(r"\benergyplus\b|\bidf\b", re.I)),
    ("EPW", re.compile(r"\bepw\b", re.I)),
    ("E57", re.compile(r"\be57\b", re.I)),
    ("LAS", re.compile(r"\blas(?:/laz)?\b", re.I)),
    ("SVG", re.compile(r"\bsvg\b", re.I)),
    ("PDF", re.compile(r"\bpdf\b", re.I)),
    ("BACnet", re.compile(r"\bbacnet\b", re.I)),
    ("Modbus", re.compile(r"\bmodbus\b", re.I)),
    ("OPC-UA", re.compile(r"\bopc[\s-]?ua\b", re.I)),
]

CAPABILITY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("bim-authoring", re.compile(r"\bauthoring\b|floor planner|bim model(?:ing|er)", re.I)),
    ("cad-drafting", re.compile(r"\bcad\b|\bdrafting\b|2d/3d", re.I)),
    ("parametric-modeling", re.compile(r"\bparametric\b|\bgrasshopper\b", re.I)),
    ("generative-design", re.compile(r"\bgenerative\b", re.I)),
    ("geometry-kernel", re.compile(r"geometry engine|geometry kernel|opencascade", re.I)),
    ("format-conversion", re.compile(r"\bconvert(?:er|ing|s)?\b|\bexport\b|\bimport\b", re.I)),
    ("schema-parsing", re.compile(r"\bpars(?:er|ing|e)\b|\btoolkit\b|\breading, writing\b", re.I)),
    ("point-cloud-processing", re.compile(r"point cloud|lidar|photogrammetry", re.I)),
    ("visualization", re.compile(r"\bviewer\b|\bvisuali[sz]|3d render", re.I)),
    ("structural-analysis", re.compile(r"\bfea\b|finite element|structural analysis|seismic", re.I)),
    ("energy-simulation", re.compile(r"energyplus|openstudio|building energy|energy simulation", re.I)),
    ("daylight-thermal", re.compile(r"daylight|thermal|solar|radiance", re.I)),
    ("cfd-airflow", re.compile(r"\bcfd\b|airflow|wind simulation", re.I)),
    ("lca-carbon", re.compile(r"\blca\b|embodied carbon|life cycle assessment", re.I)),
    ("clash-detection", re.compile(r"clash detection|interference", re.I)),
    ("ids-validation", re.compile(r"\bids\b|validation|compliance|checker", re.I)),
    ("scheduling-4d", re.compile(r"\b4d\b|schedul|gantt", re.I)),
    ("cost-estimation-5d", re.compile(r"\b5d\b|cost estimat|\bboq\b", re.I)),
    ("quantity-takeoff", re.compile(r"quantity takeoff|\bqto\b", re.I)),
    ("facility-management", re.compile(r"facility management|\bcmms\b|\bcafm\b", re.I)),
    ("iot-telemetry", re.compile(r"\biot\b|bacnet|modbus|opc[\s-]?ua|sensor", re.I)),
    ("digital-twin", re.compile(r"digital twin", re.I)),
    ("scripting-environment", re.compile(r"scripting|rapid-development|python environment", re.I)),
    ("workflow-automation", re.compile(r"automation|workflow|pipeline", re.I)),
    ("ai-agent-tooling", re.compile(r"\bmcp\b|model context protocol|\bllm\b|\bai agent\b", re.I)),
    ("robotics-fabrication", re.compile(r"robotic|cnc|fabrication|3d print", re.I)),
    ("gis-mapping", re.compile(r"\bgis\b|geospatial|qgis|citygml|cityjson", re.I)),
]

HOST_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Autodesk Revit", re.compile(r"\brevit\b", re.I)),
    ("Rhino", re.compile(r"\brhino(?:3d)?\b", re.I)),
    ("Grasshopper", re.compile(r"\bgrasshopper\b", re.I)),
    ("Blender", re.compile(r"\bblender\b", re.I)),
    ("FreeCAD", re.compile(r"\bfreecad\b", re.I)),
    ("QGIS", re.compile(r"\bqgis\b", re.I)),
]


def dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def infer_profile(entry: dict[str, Any]) -> dict[str, Any]:
    gh = entry.get("github") or {}
    text = f"{entry['name']} {entry['description']} {' '.join(entry.get('tags') or [])} {' '.join(gh.get('topics') or [])}"
    cat_defaults = CATEGORY_DEFAULTS.get(entry["category"], {})

    # Form factor & deployment
    form_factors = list(cat_defaults.get("form_factor") or [])
    deployments: list[str] = []
    interfaces: list[str] = []
    os_list = list(cat_defaults.get("os") or [])

    if re.search(r"\bmcp\b|model context protocol", text, re.I):
        form_factors.append("mcp-server")
        interfaces.append("mcp")
    if re.search(r"\bplugin\b|\badd-?in\b|\bextension\b", text, re.I):
        form_factors.append("plugin")
    if re.search(r"\blibrary\b|\btoolkit\b|\bpackage\b|\bmodule\b", text, re.I):
        form_factors.append("library")
    if re.search(r"\bsdk\b", text, re.I):
        form_factors.append("sdk")
    if re.search(r"\bcli\b|command[- ]line", text, re.I):
        form_factors.append("cli")
        interfaces.append("cli")
    if re.search(r"browser[- ]based|web[- ]based|\bweb app\b|\bwebgl\b|\bwebgpu\b|\bthree\.js\b", text, re.I):
        form_factors.append("web-app")
        deployments.append("cloud-saas" if not entry.get("github_url") else "self-hosted")
        interfaces.append("web-ui")
        os_list.append("web")
    if re.search(r"\bdesktop\b|\bapplication\b|\bviewer\b", text, re.I) and "web-app" not in form_factors:
        form_factors.append("desktop-app")
        interfaces.append("gui")
    if not form_factors:
        form_factors.append("library" if gh.get("language") else "web-app")

    if not deployments:
        deployments.append("local" if "web-app" not in form_factors else "cloud-saas")

    # Language & API interfaces
    languages: list[str] = []
    if gh.get("language"):
        languages.append(gh["language"])
    if re.search(r"\bpython\b", text, re.I) and "Python" not in languages:
        languages.append("Python")
    if re.search(r"\btypescript\b", text, re.I) and "TypeScript" not in languages:
        languages.append("TypeScript")

    lang_lower = {l.lower() for l in languages}
    if "python" in lang_lower:
        interfaces.append("python-api")
    if "c#" in lang_lower or ".net" in text.lower():
        interfaces.append("dotnet-api")
    if "c++" in lang_lower:
        interfaces.append("cpp-api")
    if "typescript" in lang_lower or "javascript" in lang_lower:
        interfaces.append("js-ts-api")
    if "rust" in lang_lower:
        interfaces.append("rust-api")
    if re.search(r"\brest api\b|\bhttp api\b", text, re.I):
        interfaces.append("rest-api")

    # Hosts
    extends: list[dict[str, Any]] = list(cat_defaults.get("extends") or [])
    known_hosts = {e["host"] for e in extends}
    if "plugin" in form_factors:
        for host, pat in HOST_PATTERNS:
            if pat.search(text) and host not in known_hosts:
                extends.append({"host": host, "versions": None})
                known_hosts.add(host)

    # Capabilities
    capabilities = list(cat_defaults.get("capabilities") or [])
    for cap, pat in CAPABILITY_PATTERNS:
        if pat.search(text):
            capabilities.append(cap)

    # Formats
    formats: list[str] = []
    for fmt, pat in FORMAT_PATTERNS:
        if pat.search(text):
            formats.append(fmt)
    formats = dedupe(formats)
    if any(f in formats for f in ("IFC2x3", "IFC4", "IFC4.3")) and "IFC" in formats:
        formats.remove("IFC")

    openbim = [f for f in ("IFC", "BCF", "IDS", "bSDD") if any(x.startswith(f) for x in formats)]

    # Licensing
    spdx = entry.get("license_spdx")
    lic_label = entry.get("license")
    note = entry.get("license_note")
    if spdx and not note:
        pricing = "open-source"
        osi = True
    elif note:
        pricing = "commercial" if "proprietary" in note.lower() else "open-core"
        osi = False
    else:
        pricing = "free" if re.search(r"\bfree\b", text, re.I) else None
        osi = None

    profile: dict[str, Any] = {
        "$schema": SCHEMA_URI,
        "@context": CONTEXT_URI,
        "@type": ["SoftwareApplication", "SoftwareSourceCode"] if entry.get("github_url") else ["SoftwareApplication"],
        "schema_version": "0.1",
        "id": entry["id"],
        "name": entry["name"],
        "summary": entry["description"][:400],
        "links": {
            "homepage": entry.get("website") or gh.get("homepage"),
            "repository": entry.get("github_url"),
        },
        "licensing": {
            "spdx": spdx,
            "label": lic_label,
            "url": entry.get("license_url"),
            "pricing_model": pricing,
            "osi_approved": osi,
            "note": note,
            "source": entry.get("license_source"),
        },
        "system": {
            "form_factor": dedupe(form_factors),
            "deployment": dedupe(deployments),
            "programming_languages": dedupe(languages),
            "interfaces": dedupe(interfaces),
        },
        "features": {
            "capabilities": dedupe(capabilities),
        },
        "domain": {
            "aeco": {
                "category": entry["category"],
                "disciplines": list(cat_defaults.get("disciplines") or ["cross-discipline"]),
            }
        },
        "provenance": {
            "status": "archived" if gh.get("archived") else "active",
            "last_verified": date.today().isoformat(),
            "enrichment_source": "automated-repo",
        },
    }

    if extends:
        profile["system"]["extends"] = extends
    if os_list:
        profile["requirements"] = {"os": dedupe(os_list)}
    if formats:
        profile["io"] = {"reads": formats}
    if cat_defaults.get("lifecycle_stages"):
        profile["domain"]["aeco"]["lifecycle_stages"] = list(cat_defaults["lifecycle_stages"])
    if cat_defaults.get("bim_dimensions"):
        profile["domain"]["aeco"]["bim_dimensions"] = list(cat_defaults["bim_dimensions"])
    if openbim:
        profile["domain"]["aeco"]["openbim_standards"] = openbim

    return profile


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap SoftwareToolProfile JSON files from data/catalog.json.")
    parser.add_argument("--catalog", type=Path, default=Path("data/catalog.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/profiles"))
    parser.add_argument("--ids", nargs="*", help="Only bootstrap these entry IDs.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of entries to bootstrap.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing profile files.")
    args = parser.parse_args()

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    entries = catalog.get("entries", [])

    if args.ids:
        wanted = set(args.ids)
        entries = [e for e in entries if e["id"] in wanted]
    if args.limit is not None:
        entries = entries[: args.limit]

    args.output_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    skipped = 0

    for entry in entries:
        out_path = args.output_dir / f"{entry['id']}.json"
        if out_path.exists() and not args.overwrite:
            skipped += 1
            continue
        profile = infer_profile(entry)
        out_path.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written += 1

    print(f"Bootstrapped {written} profile(s) into {args.output_dir} (skipped={skipped}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
