from __future__ import annotations

import ast
import json
import re
import unittest
from pathlib import Path

from v2.installer.frontend_supply_chain import build_frontend_component_evidence


V2_ROOT = Path(__file__).resolve().parents[1]


def read(relative: str) -> str:
    return (V2_ROOT / relative).read_text(encoding="utf-8")


class CrossLayerReleaseContractTests(unittest.TestCase):
    def test_product_contract_uses_the_current_database_schema(self) -> None:
        contract = read("docs/PRODUCT-CONTRACT.md")
        self.assertIn("`schema_version=4`", contract)
        self.assertNotIn("`schema_version=3`", contract)

    def test_unsigned_elevation_bootstrap_risk_remains_an_explicit_release_gate(self) -> None:
        security = read("docs/SECURITY-DEPLOYMENT.md")
        self.assertIn("用户可写解压目录", security)
        self.assertIn("Authenticode", security)
        self.assertIn("不可变 bootstrap", security)
        self.assertIn("formal_external_release_allowed=false", security)

    def test_product_and_frontend_versions_are_v2(self) -> None:
        version = read("VERSION").strip()
        self.assertEqual(version, "2.5.2")
        package = json.loads(read("frontend/package.json"))
        self.assertEqual(package["version"], version)
        lock = json.loads(read("frontend/package-lock.json"))
        self.assertEqual(lock["version"], version)
        self.assertEqual(lock["packages"][""]["version"], version)
        self.assertEqual(package["name"], "meeting-room-v2-frontend")
        self.assertEqual(
            package["scripts"]["build"],
            "vite build && node ../docs/help/build.mjs --output "
            "dist/client/help/index.html",
        )
        self.assertIn("node v2/docs/help/test.mjs", read("scripts/check.sh"))
        self.assertIn('PRODUCT_VERSION = "V2.5.2"', read("backend/v2app/__init__.py"))
        installer = read("installer/installer_core.py")
        self.assertIn('VERSION = "2.5.2"', installer)
        self.assertIn('RELEASE = "V2.5.2"', installer)

    def test_help_center_gate_is_a_real_workflow_step(self) -> None:
        # 帮助内容门禁必须在 CI 与候选车道中真实执行，不能只靠 check.sh 文本引用
        # （曾出现三个 OS 车道都不跑该测试、删帮助文章仍全绿的缺口）。
        command = "node v2/docs/help/test.mjs"
        ci_workflow = (V2_ROOT.parent / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        candidate_workflow = (
            V2_ROOT.parent / ".github/workflows/release-candidate.yml"
        ).read_text(encoding="utf-8")
        self.assertEqual(
            ci_workflow.count(command),
            3,
            "ci.yml 三个 OS 车道都必须显式执行帮助门禁",
        )
        self.assertIn("- name: Help center content and evidence gate", ci_workflow)
        self.assertEqual(
            candidate_workflow.count(command),
            2,
            "candidate-linux 与 candidate-macos 都必须在候选构建前显式执行帮助门禁",
        )

    def test_api_schema_and_role_enum_are_shared(self) -> None:
        frontend = "\n".join(
            read(relative)
            for relative in (
                "frontend/src/api.js",
                "frontend/src/domain.js",
                "frontend/src/App.jsx",
            )
        )
        backend = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted((V2_ROOT / "backend").rglob("*.py"))
        )
        self.assertIn('API_BASE = "/api/v1"', frontend)
        self.assertIn("('admin', 'employee')", backend)
        self.assertNotRegex(frontend + backend, r"(?<![A-Za-z])staff(?![A-Za-z])")
        self.assertIn('getActivity: () => request("/activity")', frontend)
        self.assertNotIn("getActivityDay", frontend)
        self.assertIn('url_prefix="/api/v1/activity"', backend)
        self.assertIn('url_prefix="/api/v1/reports"', backend)

    def test_sync_api_and_account_guard_are_consistent_across_layers(self) -> None:
        client = read("frontend/src/api.js")
        server = read("backend/v2app/api/core.py")
        security = read("backend/v2app/security.py")
        contract = read("docs/API-CONTRACT.md")
        self.assertIn('request("/sync"', client)
        self.assertIn('@bp.get("/sync")', server)
        self.assertIn("GET /api/v1/sync", contract)
        for source in (security, client, contract):
            self.assertIn("X-Background-User", source)
        for field in ("syncRevision", "revision", "userId", "serverDate", "serverTime"):
            self.assertIn(f'"{field}"', server)
            self.assertIn(field, contract)

    def test_api_contract_covers_upcoming_room_impact_and_read_only_integrations(self) -> None:
        contract = read("docs/API-CONTRACT.md")
        reservations = read("backend/v2app/api/reservations.py")
        reservation_service = read("backend/v2app/services/reservations.py")
        admin = read("backend/v2app/api/admin.py")
        system = read("backend/v2app/api/system.py")

        self.assertIn('@bp.get("/upcoming")', reservations)
        self.assertIn("GET /api/v1/reservations/upcoming", contract)
        self.assertIn("当前登录用户本人", contract)
        self.assertIn("r.owner_user_id = ? AND r.status = 'active'", reservation_service)

        self.assertIn('@bp.get("/rooms/<room_id>/deletion-impact")', admin)
        self.assertIn("GET /api/v1/rooms/{id}/deletion-impact", contract)
        self.assertIn("LIMIT 50", admin)
        for field in ('"room"', '"total"', '"items"'):
            self.assertIn(field, admin)
        self.assertIn("前 50 个完整预约投影", contract)
        self.assertIn("ROOM_HAS_FUTURE_BOOKINGS", contract)
        self.assertIn("total` 可能大于 conflicts 长度", contract)

        self.assertIn('TOKEN_SCOPES = {"rooms:read", "availability:read", "health:read"}', system)
        for endpoint in ("rooms", "availability", "health"):
            self.assertIn(f'@bp.get("/integration/{endpoint}")', system)
            self.assertIn(f"GET /api/v1/integration/{endpoint}", contract)
        for code in ("TOKEN_REQUIRED", "TOKEN_INVALID", "TOKEN_EXPIRED", "TOKEN_SCOPE_FORBIDDEN"):
            self.assertIn(code, system)
            self.assertIn(code, contract)
        self.assertIn('"slots": slots', system)
        self.assertIn('"productVersion": current_app.config["PRODUCT_VERSION"]', system)

    def test_personal_center_delegates_activity_to_the_data_center(self) -> None:
        reports = read("backend/v2app/services/reporting.py")
        app = read("frontend/src/App.jsx")
        frontend = read("frontend/src/features/profile/PersonalCenter.jsx")
        self.assertIn('return _user_scope(actor, "self")', reports)
        self.assertIn("r.owner_user_id = ?", reports)
        self.assertNotIn("api.getReportOverview", app)
        self.assertNotIn("profileTab", app)
        self.assertIn("管理个人资料与工作偏好", frontend)
        self.assertIn('aria-label="个人设置"', frontend)
        for obsolete in ("我的活动", "本月服务概览", "查看数据中心", "活动数据", "profile-heatmap"):
            self.assertNotIn(obsolete, frontend)

    def test_external_reminder_template_default_and_privacy_match_across_layers(self) -> None:
        default_template = (
            "【笔录提醒】{当事人姓名}您好，您预约的笔录时间为{日期} {开始时间}，"
            "地点：{笔录室}，请提前到达。如有变动我们会再联系您。"
        )
        database = read("backend/v2app/db.py")
        frontend = read("frontend/src/features/reminders/reminder-template.js")
        contract = read("docs/API-CONTRACT.md")
        database_module = ast.parse(database)
        backend_default = next(
            ast.literal_eval(node.value)
            for node in database_module.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name)
                and target.id == "DEFAULT_REMINDER_TEMPLATE"
                for target in node.targets
            )
        )
        frontend_default = json.loads(
            re.search(
                r"export const DEFAULT_REMINDER_TEMPLATE = (\".*\");",
                frontend,
            ).group(1)
        )
        self.assertEqual(backend_default, default_template)
        self.assertEqual(frontend_default, default_template)
        for token in ("{当事人姓名}", "{日期}", "{开始时间}", "{结束时间}", "{笔录室}"):
            self.assertIn(token, frontend)
            self.assertIn(token, contract)
        variable_block = frontend.split("REMINDER_TEMPLATE_VARIABLES = [", 1)[1].split("];", 1)[0]
        for forbidden in ("案号", "用途", "备注", "caseNumber", "purpose", "notes"):
            self.assertNotIn(forbidden, variable_block)

    def test_production_frontend_has_no_synthetic_business_state(self) -> None:
        source = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted((V2_ROOT / "frontend" / "src").rglob("*"))
            if path.is_file() and path.suffix in {".css", ".html", ".js", ".jsx", ".json", ".mjs"}
        )
        for forbidden in (
            "demo123",
            "demo1234",
            "TEST-2026",
            "INITIAL_CALENDAR_BOOKINGS",
            "/api/v2",
        ):
            self.assertNotIn(forbidden, source)
        self.assertNotRegex(
            source,
            r"\b(?:id|reservationId)\s*[:=]\s*(?:String\()?Date\.now\(\)",
        )

    def test_database_filename_and_generation_match_updater(self) -> None:
        app_factory = read("backend/v2app/__init__.py")
        database = read("backend/v2app/db.py")
        updater = read("installer/update_core.py")
        self.assertIn('data_dir / "reservation.db"', app_factory)
        self.assertIn('"data" / "reservation.db"', updater)
        self.assertRegex(database, r"PRODUCT_GENERATION\s*=\s*2")
        self.assertRegex(database, r"SCHEMA_VERSION\s*=\s*4")
        self.assertIn(
            "SUPPORTED_SCHEMA_VERSIONS = frozenset({1, 2, 3, SCHEMA_VERSION})", database
        )
        self.assertIn("SUPPORTED_DATABASE_SCHEMA_VERSIONS", updater)

    def test_backend_and_updater_accept_the_same_database_schemas(self) -> None:
        from v2.backend.v2app.db import SUPPORTED_SCHEMA_VERSIONS
        from v2.installer.update_core import SUPPORTED_DATABASE_SCHEMA_VERSIONS

        self.assertEqual(
            set(SUPPORTED_SCHEMA_VERSIONS),
            set(SUPPORTED_DATABASE_SCHEMA_VERSIONS),
            "后端与累计升级器支持的数据库 schema 集不一致",
        )

    def test_restore_entry_backup_schema_range_matches_update_core(self) -> None:
        # ⑥ 从备份恢复.bat 的备份配对校验以 -lt/-gt 硬编码 schema 上下界；
        # update_core.SUPPORTED_DATABASE_SCHEMA_VERSIONS 是唯一真值。两者漂移会让
        # ⑥ 拒收当前版本的合法备份（T2-B6 真机缺陷即此形态），这里让漂移直接变红。
        from v2.installer.update_core import SUPPORTED_DATABASE_SCHEMA_VERSIONS

        restore_entry = read("installer/payload_templates/⑥ 从备份恢复.bat")
        lower = re.search(r"databaseSchemaVersion\s+-lt\s+(\d+)", restore_entry)
        upper = re.search(r"databaseSchemaVersion\s+-gt\s+(\d+)", restore_entry)
        self.assertIsNotNone(lower, "⑥ 恢复入口缺少 schema 下界检查")
        self.assertIsNotNone(upper, "⑥ 恢复入口缺少 schema 上界检查")
        accepted = set(range(int(lower.group(1)), int(upper.group(1)) + 1))
        self.assertEqual(
            accepted,
            set(SUPPORTED_DATABASE_SCHEMA_VERSIONS),
            "⑥ 恢复入口的备份 schema 范围与 update_core 支持集不一致",
        )

    def test_installer_and_backend_share_secret_and_health_contracts(self) -> None:
        installer = read("installer/installer_core.py")
        identity = read("backend/v2app/runtime/identity.py")
        app_factory = read("backend/v2app/__init__.py")
        self.assertIn("secrets.token_hex(32)", installer)
        self.assertIn('r"[0-9a-f]{64}"', identity)
        for key in (
            "product_generation",
            "install_id",
            "setup_complete",
            "bind_mode",
            "port",
        ):
            self.assertIn(f'"{key}"', installer)
            self.assertIn(f'"{key}"', app_factory)

    def test_frontend_build_output_matches_backend_static_default(self) -> None:
        vite = read("frontend/vite.config.mjs")
        app_factory = read("backend/v2app/__init__.py")
        service = read("backend/service.py")
        self.assertIn('outDir: "dist/client"', vite)
        self.assertIn('/ "dist" / "client"', app_factory)
        self.assertIn('"STATIC_DIR": str(APP_DIR / "static")', service)

    def test_service_runtime_sources_and_payload_dependencies_are_present(self) -> None:
        for relative in (
            "backend/service.py",
            "backend/server.py",
            "backend/backup.py",
            "backend/restore.py",
            "backend/requirements-win-amd64.lock",
            "backend/v2app/runtime/__init__.py",
            "backend/v2app/runtime/identity.py",
            "backend/v2app/runtime/install_state.py",
        ):
            self.assertTrue((V2_ROOT / relative).is_file(), relative)
        assembler = read("installer/assemble_payload.py")
        for name in (
            "service.py",
            "server.py",
            "backup.py",
            "restore.py",
            "requirements.txt",
            "requirements-win-amd64.lock",
        ):
            self.assertIn(f'"{name}"', assembler)
        self.assertIn('app / "static"', assembler)

    def test_runtime_dependencies_are_exact(self) -> None:
        requirements = [
            line.strip()
            for line in read("backend/requirements.txt").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        self.assertEqual(requirements, ["Flask==3.1.3", "waitress==3.0.2"])
        self.assertTrue(all("==" in requirement for requirement in requirements))

        lock = read("backend/requirements-win-amd64.lock")
        locked = re.findall(
            r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([^\\\s]+) \\\n"
            r"\s+--hash=sha256:([0-9a-f]{64})$",
            lock,
            flags=re.MULTILINE,
        )
        self.assertEqual(len(locked), 11)
        self.assertEqual(len({name.casefold() for name, _, _ in locked}), 11)
        self.assertIn(("Flask", "3.1.3"), {(name, version) for name, version, _ in locked})
        self.assertIn(("waitress", "3.0.2"), {(name, version) for name, version, _ in locked})

    def test_bootstrap_can_rebuild_a_broken_or_moved_virtual_environment(self) -> None:
        bootstrap = read("scripts/bootstrap-dev.sh")
        self.assertIn('if [ -x "$backend_root/.venv/bin/python" ]', bootstrap)
        self.assertIn(
            'uv venv --clear --cache-dir "$uv_cache" --python "$python_bin"',
            bootstrap,
        )

    def test_frozen_runtime_layout_is_isolated_and_traceable(self) -> None:
        core = read("installer/installer_core.py")
        builder = read("installer/build_runtime.py")
        package_builder = read("installer/build_package.py")
        self.assertIn(
            'RUNTIME_PTH_LINES = ("python313.zip", ".", "Lib\\\\site-packages", "..\\\\app")',
            core,
        )
        module = ast.parse(core)
        pth_lines = next(
            ast.literal_eval(node.value)
            for node in module.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == "RUNTIME_PTH_LINES"
                for target in node.targets
            )
        )
        self.assertNotIn("..", pth_lines)
        self.assertNotIn("import site", pth_lines)
        self.assertIn("APPROVED_PYTHON_SOURCE_URL", builder)
        self.assertIn("python-3.13.14-embed-amd64.zip", core)
        self.assertIn(
            "90b4e5b9898b72d744650524bff92377c367f44bd5fbd09e3148656c080ad907",
            core,
        )
        self.assertIn(
            "e1eca4d7649cd615d9d31da8ef961cdc157be0458a289c3bb27bdd619f42a1cc",
            core,
        )
        self.assertIn("runtime 完整文件树不是项目批准的正式候选", core)
        for material, constant in (
            ("runtime-provenance.json", "RUNTIME_PROVENANCE_FILE"),
            ("requirements.lock", "RUNTIME_LOCK_FILE"),
            ("sbom.cdx.json", "RUNTIME_SBOM_FILE"),
            ("THIRD-PARTY-NOTICES.txt", "RUNTIME_NOTICES_FILE"),
        ):
            self.assertIn(material, core)
            self.assertIn(constant, package_builder)

    def test_artifact_sbom_binds_frontend_production_lock(self) -> None:
        evidence = json.loads(
            build_frontend_component_evidence(
                V2_ROOT / "frontend" / "package-lock.json"
            )
        )
        names = {component["name"] for component in evidence["components"]}
        self.assertTrue({"react", "react-dom", "@phosphor-icons/react"}.issubset(names))
        self.assertNotIn("vite", names)
        assembler = read("installer/assemble_payload.py")
        package_builder = read("installer/build_package.py")
        reproducible = read("../.github/scripts/v2-reproducible-build.sh")
        self.assertIn('parser.add_argument("--frontend-lock"', assembler)
        self.assertIn("make_artifact_sbom", package_builder)
        self.assertIn("--frontend-lock v2/frontend/package-lock.json", reproducible)

    def test_shipped_windows_guide_uses_current_product_version(self) -> None:
        guide = read("installer/payload_templates/使用说明.txt")
        self.assertTrue(guide.startswith("会议室预约系统 V2.5.2 使用说明"))
        self.assertNotIn("V2.2.0", guide)

    def test_public_frontend_contract_rejects_extra_fields(self) -> None:
        contract = read("frontend/src/public-contract.js")
        self.assertIn(
            'new Set(["serverDate", "serverTime", "status", "lastUpdatedAt", "rooms"])',
            contract,
        )
        self.assertIn('new Set(["maskedPartyName", "start", "end"])', contract)
        for private_field in ("caseNumber", "notes", "ownerId", "department", "tagId"):
            self.assertNotIn(f'"{private_field}"', contract)

    def test_installer_is_fresh_install_only(self) -> None:
        builder = read("installer/build_package.py")
        core = read("installer/installer_core.py")
        self.assertIn('"kind": "fresh-install"', builder)
        self.assertIn('SERVICE_ENTRYPOINT = "_程序文件/app/service.py"', core)
        self.assertIn('PRODUCT_DIRECTORY_NAME = "会议室预约系统V2"', core)
        self.assertNotIn("os.walk(Path.home()", core)
        self.assertNotIn("rglob(\"reservation.db\")", core)

    def test_windows_candidate_gate_distinguishes_infrastructure_failures(self) -> None:
        launcher = read("installer/安装V2.5.2.bat")
        workflow = (V2_ROOT.parent / ".github/workflows/release-candidate.yml").read_text(
            encoding="utf-8"
        )
        gate = (V2_ROOT.parent / ".github/scripts/v2-windows-candidate-gate.ps1").read_text(
            encoding="utf-8"
        )
        for marker, code in (
            ("MISSING_TOOL_DIR", 11),
            ("MISSING_RUNTIME_PYTHON", 12),
            ("MISSING_PRODUCT_INPUT", 13),
            ("PYTHON_START_FAILED", 14),
        ):
            self.assertIn(f"MRV2_GATE={marker}", launcher)
            self.assertIn(f"exit /b {code}", launcher)
        for marker in (
            "MISSING_LAUNCHER",
            "MISSING_TOOL_DIR",
            "MISSING_RUNTIME_PYTHON",
            "MISSING_PRODUCT_INPUT",
            "PYTHON_START_FAILED",
            "PRODUCT_RC_1",
            "PRODUCT_RC_0",
        ):
            self.assertIn(f"MRV2_GATE={marker}", gate)
        self.assertIn("MRV2_INSTALLER_RESULT=%INSTALL_RC%", launcher)
        self.assertIn('"missing-launcher"', gate)
        self.assertIn('"missing-python"', gate)
        self.assertIn('"missing-product"', gate)
        self.assertIn('"④ 停止本次后台系统.bat"', gate)
        self.assertIn("Invoke-CandidateBat $installRoot", gate)
        self.assertIn("formal candidate cleanup", gate)
        self.assertIn(
            "actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131",
            workflow,
        )
        self.assertIn("v2-windows-candidate-gate.ps1", workflow)
        reproducible = (V2_ROOT.parent / ".github/scripts/v2-reproducible-build.sh").read_text(
            encoding="utf-8"
        )
        self.assertIn("MRV2_REPRODUCIBLE_BUILD=PASS", reproducible)
        self.assertIn("for label in first second", reproducible)
        self.assertIn("npm ci", reproducible)
        self.assertIn("v2.installer.build_runtime", reproducible)
        self.assertIn("v2.installer.assemble_payload", reproducible)
        self.assertIn("v2.installer.build_package", reproducible)
        self.assertIn("v2.installer.build_update_package", reproducible)
        self.assertIn("v2-reproducible-build.sh", workflow)
        self.assertIn('version=$(tr -d', reproducible)
        self.assertIn('artifact="会议室预约系统-V${version}-安装包.zip"', reproducible)
        self.assertIn('update_artifact="会议室预约系统-V${version}-累计升级包.zip"', reproducible)
        self.assertIn('$version = (Get-Content -LiteralPath "v2/VERSION"', gate)
        self.assertIn('$artifactName = "会议室预约系统-V$version-安装包.zip"', gate)
        self.assertIn('$launcherName = "安装V$version.bat"', gate)
        self.assertNotIn("V2.0.0-安装包.zip", workflow)
        self.assertNotIn("V2.0.0-安装包.zip", reproducible)
        self.assertNotIn("V2.0.0-安装包.zip", gate)
        self.assertIn("v2-windows-update-package-gate.ps1", workflow)

    def test_admin_edit_uses_owner_personal_tags_across_layers(self) -> None:
        bootstrap = read("backend/v2app/api/core.py")
        domain = read("frontend/src/domain.js")
        app = read("frontend/src/App.jsx")
        self.assertIn('item["personalTags"] = _serialize_personal_tags(row)', bootstrap)
        self.assertIn("users.find((user) => user?.id === booking.ownerId)", domain)
        self.assertIn('reason: "OWNER_TAGS_MISSING"', domain)
        self.assertIn("ownerTags.ownerTagsAvailable", app)

    def test_v220_cumulative_updater_is_production_code_but_release_gated(self) -> None:
        updater = read("installer/update_core.py")
        builder = read("installer/build_update_package.py")
        entry = read("installer/update.py")
        launcher = read("installer/升级到V2.5.2.bat")
        installer_readme = read("installer/README.md")
        self.assertIn("PRODUCTION_UPDATE_SUPPORTED = True", updater)
        self.assertIn('SUPPORTED_SOURCE_VERSIONS = frozenset({"2.1.0"})', updater)
        self.assertIn('"kind": "v2-cumulative-update"', builder)
        self.assertIn('"formal_external_release_allowed": False', builder)
        self.assertIn("V2UpdateTransaction", entry)
        self.assertIn("MRV2_UPDATER_RESULT=%UPDATE_RC%", launcher)
        self.assertIn("累计升级", installer_readme)

    def test_data_center_permissions_and_csv_are_server_enforced(self) -> None:
        bootstrap = read("backend/v2app/api/core.py")
        reporting = read("backend/v2app/services/reporting.py")
        reports = read("backend/v2app/api/reports.py")
        frontend = read("frontend/src/features/reports/DataCenter.jsx")
        for permission in ("viewReports", "viewOverallReports", "viewOtherUserReports"):
            self.assertIn(f'"{permission}"', bootstrap)
        self.assertIn('if role == "employee"', reporting)
        self.assertIn('ApiError(403, "FORBIDDEN"', reporting)
        self.assertIn('@bp.get("/overview")', reports)
        self.assertIn('@bp.get("/reservations.csv")', reports)
        self.assertIn('write_security_audit(', reports)
        self.assertIn('action="report.csv_exported"', reports)
        self.assertIn("数据中心", frontend)
        self.assertIn('>导出{isOverall ? "全单位" : scopeLabel}的服务记录', frontend)

    def test_operator_failure_messages_are_actionable_and_do_not_echo_exceptions(self) -> None:
        service = read("backend/service.py")
        backup = read("backend/backup.py")
        restore = read("backend/restore.py")
        self.assertIn("8080 端口已被其他程序占用", service)
        self.assertIn("_程序文件\\\\logs\\\\backup.log", backup)
        self.assertIn("_程序文件\\\\logs\\\\restore.log", restore)
        self.assertNotIn('print(f"V2 服务操作失败：{error}"', service)
        self.assertNotIn('print(f"备份失败：{error}"', backup)
        self.assertNotIn('print(f"恢复失败：{error}"', restore)


if __name__ == "__main__":
    unittest.main()
