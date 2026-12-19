from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd, valid_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, replace_in_file, rm, rmdir, save
from conan.tools.scm import Version
import os

required_conan_version = ">=2.1"


class VLinkConan(ConanFile):
    name = "vlink"
    description = "High-performance communication middleware for autonomous driving and embodied AI"
    license = "Apache-2.0"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://vlink.work"
    topics = ("middleware", "automotive", "robotics", "ipc", "dds", "zero-copy")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
        "with_c_api": [True, False],
        "with_security": [True, False],
        "with_sqlite": [True, False],
        "with_zstd": [True, False],
        "with_simd": [True, False],
        "with_intra": [True, False],
        "with_dds": [True, False],
        "with_ddsc": [True, False],
        "with_shm": [True, False],
        "with_proxy": [True, False],
        "with_launcher": [True, False],
        "with_cli": [True, False],
        "with_exprtk": [True, False],
        "with_webviz": [True, False],
    }
    default_options = {
        "shared": False,
        "fPIC": True,
        "with_c_api": True,
        "with_security": True,
        "with_sqlite": True,
        "with_zstd": True,
        "with_simd": True,
        "with_intra": True,
        "with_dds": True,
        "with_ddsc": True,
        "with_shm": True,
        "with_proxy": True,
        "with_launcher": True,
        "with_cli": True,
        "with_exprtk": True,
        "with_webviz": True,
    }

    @property
    def _need_argparse(self):
        return bool(
            self.options.with_proxy
            or self.options.with_launcher
            or self.options.with_cli
            or self.options.with_webviz
        )

    @property
    def _need_bitsery(self):
        return bool(self.options.with_proxy or self.options.with_launcher)

    @property
    def _need_exprtk(self):
        return bool(self.options.with_exprtk and (self.options.with_cli or self.options.with_webviz))

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC
        if self.settings.os == "Android":
            self.options.with_shm = False

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")
        if self.options.with_ddsc and self.settings.compiler == "msvc":
            # cyclonedds/11.0.1 does not support static builds with MSVC
            self.options["cyclonedds"].shared = True

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("nlohmann_json/3.12.0")
        self.requires("tsl-robin-map/1.4.0")
        self.requires("mcap/2.2.0")
        if self.options.with_simd:
            self.requires("xsimd/14.3.0")
        if self.options.with_security:
            self.requires("openssl/[>=1.1 <4]")
        if self.options.with_sqlite:
            self.requires("sqlite3/3.55.0")
        if self.options.with_zstd:
            self.requires("zstd/[~1.5]")
        if self.options.with_dds:
            self.requires("fast-dds/3.4.3")
        if self.options.with_ddsc:
            self.requires("cyclonedds/11.0.1")
        if self.options.with_shm:
            self.requires("iceoryx/2.0.8")
        if self._need_bitsery:
            self.requires("bitsery/5.2.5")
        if self._need_argparse:
            self.requires("argparse/3.2")
        if self.options.with_launcher:
            self.requires("tomlplusplus/3.4.0")
        if self.options.with_cli or self.options.with_webviz:
            self.requires("protobuf/3.21.12")
            self.requires("flatbuffers/25.12.19")
        if self._need_exprtk:
            self.requires("exprtk/0.0.3")
        if self.options.with_webviz:
            self.requires("asio/1.29.0")

    def build_requirements(self):
        if self.options.with_webviz:
            self.tool_requires("flatbuffers/<host_version>")

    def validate(self):
        check_min_cppstd(self, 17)
        if self.options.with_webviz and not self.options.with_proxy:
            raise ConanInvalidConfiguration(
                f"{self.ref} option 'with_webviz=True' requires 'with_proxy=True'"
            )
        if self.options.with_proxy and not (self.options.with_dds or self.options.with_ddsc):
            raise ConanInvalidConfiguration(
                f"{self.ref} option 'with_proxy=True' requires 'with_dds=True' or 'with_ddsc=True'"
            )
        if self.options.with_shm and self.settings.os == "Android":
            raise ConanInvalidConfiguration(
                f"{self.ref} option 'with_shm=True' is not supported on Android"
            )
        if self.options.with_exprtk and not (self.options.with_cli or self.options.with_webviz):
            raise ConanInvalidConfiguration(
                f"{self.ref} option 'with_exprtk=True' requires 'with_cli=True' or 'with_webviz=True'"
            )

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def _replace_bundled_thirdparty(self, name, package, target, extra_cmake=""):
        thirdparty_dir = os.path.join(self.source_folder, "thirdparty", name)
        rmdir(self, os.path.join(thirdparty_dir, "include"))
        wrapper = f"vlink_thirdparty_{name.replace('-', '_')}"
        content = (
            f"find_package({package} REQUIRED CONFIG)\n"
            f"add_library({wrapper} INTERFACE)\n"
            f"add_library(thirdparty::{name} ALIAS {wrapper})\n"
            f"target_link_libraries({wrapper} INTERFACE {target})\n"
            f"{extra_cmake.format(wrapper=wrapper)}"
        )
        save(self, os.path.join(thirdparty_dir, "CMakeLists.txt"), content)

    def _remove_bundled_thirdparty(self, name):
        thirdparty_dir = os.path.join(self.source_folder, "thirdparty", name)
        rmdir(self, thirdparty_dir)
        cmakelists = os.path.join(self.source_folder, "CMakeLists.txt")
        replace_in_file(self, cmakelists, f"add_subdirectory(thirdparty/{name})", "")

    def _patch_sources(self):
        # Unvendor bundled header-only libraries in favor of ConanCenter packages.
        # Only thirdparty/lzav is kept because lzav is not yet packaged in ConanCenter.
        self._remove_bundled_thirdparty("doctest")
        self._remove_bundled_thirdparty("eigen3")

        self._replace_bundled_thirdparty("json", "nlohmann_json", "nlohmann_json::nlohmann_json")
        self._replace_bundled_thirdparty("mcap", "mcap", "mcap::mcap")
        self._replace_bundled_thirdparty("robin-map", "tsl-robin-map", "tsl::robin_map")

        if self.options.with_simd:
            self._replace_bundled_thirdparty("xsimd", "xsimd", "xsimd")
        else:
            self._remove_bundled_thirdparty("xsimd")

        if self._need_argparse:
            self._replace_bundled_thirdparty("argparse", "argparse", "argparse::argparse")
        else:
            self._remove_bundled_thirdparty("argparse")

        if self._need_bitsery:
            self._replace_bundled_thirdparty("bitsery", "Bitsery", "Bitsery::bitsery")
        else:
            self._remove_bundled_thirdparty("bitsery")

        if self.options.with_launcher:
            self._replace_bundled_thirdparty("tomlplusplus", "tomlplusplus", "tomlplusplus::tomlplusplus")
        else:
            self._remove_bundled_thirdparty("tomlplusplus")

        if self._need_exprtk:
            exprtk_defs = (
                "target_compile_definitions({wrapper} INTERFACE\n"
                "  exprtk_disable_comments\n"
                "  exprtk_disable_rtl_io\n"
                "  exprtk_disable_rtl_io_file\n"
                "  exprtk_disable_rtl_vecops\n"
                "  exprtk_disable_string_capabilities\n"
                "  exprtk_disable_break_continue\n"
                "  exprtk_disable_return_statement\n"
                "  exprtk_disable_caseinsensitivity\n"
                "  exprtk_disable_superscalar_unroll\n"
                ")\n"
            )
            self._replace_bundled_thirdparty("exprtk", "exprtk", "exprtk::exprtk", exprtk_defs)
            replace_in_file(
                self,
                os.path.join(self.source_folder, "src", "external", "exprtk_api", "exprtk_api.cc"),
                "#include <exprtk/exprtk.hpp>",
                "#include <exprtk.hpp>",
            )
        else:
            self._remove_bundled_thirdparty("exprtk")

        if self.options.with_webviz:
            self._replace_bundled_thirdparty(
                "asio",
                "asio",
                "asio::asio",
                'target_compile_definitions({wrapper} INTERFACE "ASIO_STANDALONE")\n',
            )
            # thirdparty/websocketpp is kept because VLink extends it with
            # set_max_send_queue_size / set_max_send_buffer_size not present in upstream 0.8.2.
        else:
            self._remove_bundled_thirdparty("asio")
            self._remove_bundled_thirdparty("websocketpp")

        # Cross-platform build portability fixes:
        # 1) Apple Clang arm64: __has_builtin(__yield) is true without declaring __yield().
        replace_in_file(
            self,
            os.path.join(self.source_folder, "include", "vlink", "base", "utils.h"),
            "#if __has_builtin(__yield)",
            "#if __has_builtin(__yield) && !defined(__APPLE__)",
        )
        # 2) MSVC x86 (32-bit): guard 64-bit sizeof(Bytes)==128 check with _M_IX86.
        replace_in_file(
            self,
            os.path.join(self.source_folder, "src", "base", "bytes.cc"),
            "defined(__i386__)",
            "defined(__i386__) || defined(_M_IX86)",
        )
        # 3) MSVC Debug: foxglove_server.cc exceeds COFF section limit without /bigobj.
        if self.options.with_webviz:
            replace_in_file(
                self,
                os.path.join(self.source_folder, "viz", "webviz", "foxglove", "CMakeLists.txt"),
                "target_compile_options(${PROJECT_NAME} PRIVATE /wd4127)",
                "target_compile_options(${PROJECT_NAME} PRIVATE /wd4127 /bigobj)",
            )
        # 4) GCC static: propagate -Wl,--allow-multiple-definition from vlink-shm to consumers
        #    (iceoryx_posh + iceoryx_posh_roudi duplicate iox::LoggingComponentPosh::C_NAME).
        if self.options.with_shm and not self.options.shared:
            replace_in_file(
                self,
                os.path.join(self.source_folder, "src", "transports", "shm", "CMakeLists.txt"),
                'target_link_options(${PROJECT_NAME} PRIVATE "-Wl,--allow-multiple-definition")',
                'target_link_options(${PROJECT_NAME} PUBLIC "-Wl,--allow-multiple-definition")',
            )

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["CMAKE_INTERPROCEDURAL_OPTIMIZATION"] = False
        tc.cache_variables["ENABLE_CPM"] = False
        tc.cache_variables["ENABLE_CPM_ALL"] = False
        tc.cache_variables["ENABLE_CCACHE_BUILD"] = False
        tc.cache_variables["ENABLE_DOC"] = False
        tc.cache_variables["ENABLE_CXX_STD_20"] = valid_min_cppstd(self, 20)
        tc.cache_variables["ENABLE_C_API"] = bool(self.options.with_c_api)
        tc.cache_variables["ENABLE_PYTHON_API"] = False
        tc.cache_variables["ENABLE_SECURITY"] = bool(self.options.with_security)
        tc.cache_variables["ENABLE_SQLITE"] = bool(self.options.with_sqlite)
        tc.cache_variables["ENABLE_ZSTD"] = bool(self.options.with_zstd)
        tc.cache_variables["ENABLE_SIMD"] = bool(self.options.with_simd)
        tc.cache_variables["ENABLE_PROXY"] = bool(self.options.with_proxy)
        tc.cache_variables["ENABLE_LAUNCHER"] = bool(self.options.with_launcher)
        tc.cache_variables["ENABLE_VIEWER"] = False
        tc.cache_variables["ENABLE_WEBVIZ"] = bool(self.options.with_webviz)
        tc.cache_variables["ENABLE_WEBVIZ_FOXGLOVE"] = bool(self.options.with_webviz)
        tc.cache_variables["ENABLE_WEBVIZ_RERUN"] = False
        tc.cache_variables["ENABLE_EXPRTK"] = bool(self.options.with_exprtk)
        tc.cache_variables["ENABLE_SYMLINKS"] = False
        tc.cache_variables["ENABLE_COMPLETIONS"] = False
        tc.cache_variables["ENABLE_EXAMPLES"] = False
        tc.cache_variables["ENABLE_EXAMPLES_ALL"] = False
        tc.cache_variables["ENABLE_TEST"] = False
        tc.cache_variables["ENABLE_TEST_WARN"] = False
        tc.cache_variables["ENABLE_TEST_SANITIZE"] = False
        tc.cache_variables["ENABLE_TEST_COVERAGE"] = False

        if self.options.with_webviz:
            flatc_ext = ".exe" if self.settings_build.os == "Windows" else ""
            flatc_bin = os.path.join(
                self.dependencies.build["flatbuffers"].package_folder,
                "bin",
                f"flatc{flatc_ext}",
            )
            tc.cache_variables["VLINK_FLATC_PROGRAM"] = flatc_bin.replace("\\", "/")

        cli_enabled = bool(self.options.with_cli)
        for cli_opt in (
            "ENABLE_CLI_INFO",
            "ENABLE_CLI_BAG",
            "ENABLE_CLI_TRIGGER",
            "ENABLE_CLI_EPROTO",
            "ENABLE_CLI_EFBS",
            "ENABLE_CLI_LIST",
            "ENABLE_CLI_MONITOR",
            "ENABLE_CLI_PARSE",
            "ENABLE_CLI_CHECK",
            "ENABLE_CLI_BENCH",
        ):
            tc.cache_variables[cli_opt] = cli_enabled

        tc.cache_variables["SKIP_INTRA"] = not bool(self.options.with_intra)
        tc.cache_variables["SKIP_DDS"] = not bool(self.options.with_dds)
        if self.options.with_dds:
            tc.cache_variables["CMAKE_DISABLE_FIND_PACKAGE_fastrtps"] = True
        tc.cache_variables["SKIP_DDSC"] = not bool(self.options.with_ddsc)
        tc.cache_variables["SKIP_SHM"] = not bool(self.options.with_shm)
        if self.options.with_shm:
            tc.cache_variables["CMAKE_DISABLE_FIND_PACKAGE_iceoryx_posh"] = True
        tc.cache_variables["SKIP_SHM2"] = True
        tc.cache_variables["SKIP_ZENOH"] = True
        tc.cache_variables["SKIP_DDSR"] = True
        tc.cache_variables["SKIP_SOMEIP"] = True
        tc.cache_variables["SKIP_VSOMEIP"] = True
        tc.cache_variables["SKIP_FDBUS"] = True
        tc.cache_variables["SKIP_MQTT"] = True
        tc.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        self._patch_sources()
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", src=self.source_folder, dst=os.path.join(self.package_folder, "licenses"))
        copy(
            self,
            "LICENSE",
            src=os.path.join(self.source_folder, "thirdparty", "lzav"),
            dst=os.path.join(self.package_folder, "licenses", "lzav"),
        )
        if self.options.with_webviz:
            copy(
                self,
                "COPYING",
                src=os.path.join(self.source_folder, "thirdparty", "websocketpp"),
                dst=os.path.join(self.package_folder, "licenses", "websocketpp"),
            )
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))
        rmdir(self, os.path.join(self.package_folder, "share"))
        rmdir(self, os.path.join(self.package_folder, "etc"))
        rm(self, "vlink-setup.bat", os.path.join(self.package_folder, "bin"))
        rm(self, "*.pdb", self.package_folder, recursive=True)

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "vlink")
        self.cpp_info.set_property("cmake_target_name", "vlink::all_components")

        core = self.cpp_info.components["vlink"]
        core.libs = ["vlink"]
        core.set_property("cmake_target_name", "vlink::vlink")
        core.set_property("cmake_target_aliases", ["vlink"])
        if not self.options.shared:
            core.defines.append("VLINK_LIBRARY_STATIC")
        core.requires = [
            "nlohmann_json::nlohmann_json",
            "tsl-robin-map::tsl-robin-map",
            "mcap::mcap",
        ]
        if self.options.with_simd:
            core.requires.append("xsimd::xsimd")
        if self.options.with_security:
            core.requires.append("openssl::crypto")
        if self.options.with_sqlite:
            core.requires.append("sqlite3::sqlite")
        if self.options.with_zstd:
            core.requires.append("zstd::zstdlib")
        if self.settings.os in ["Linux", "FreeBSD"]:
            core.system_libs.extend(["pthread", "rt"])
            if self.settings.os == "Linux":
                core.system_libs.append("dl")
                if self.settings.compiler == "gcc" and Version(self.settings.compiler.version) < "9":
                    core.system_libs.append("stdc++fs")
        elif self.settings.os == "Android":
            core.system_libs.append("log")
        elif self.settings.os == "Windows":
            core.system_libs.extend(["iphlpapi", "ws2_32"])

        transport_components = ["vlink"]

        if self.options.with_intra:
            intra = self.cpp_info.components["intra"]
            intra.libs = ["vlink-intra"]
            intra.requires = ["vlink"]
            intra.defines = ["VLINK_SUPPORT_INTRA"]
            intra.set_property("cmake_target_name", "vlink::intra")
            intra.set_property("cmake_target_aliases", ["vlink-intra"])
            transport_components.append("intra")

        if self.options.with_dds:
            dds = self.cpp_info.components["dds"]
            dds.libs = ["vlink-dds"]
            dds.requires = ["vlink", "fast-dds::fast-dds"]
            dds.defines = ["VLINK_SUPPORT_DDS"]
            dds.set_property("cmake_target_name", "vlink::dds")
            dds.set_property("cmake_target_aliases", ["vlink-dds"])
            transport_components.append("dds")

        if self.options.with_ddsc:
            ddsc = self.cpp_info.components["ddsc"]
            ddsc.libs = ["vlink-ddsc"]
            ddsc.requires = ["vlink", "cyclonedds::CycloneDDS"]
            ddsc.defines = ["VLINK_SUPPORT_DDSC"]
            if self.settings.os == "Windows":
                ddsc.system_libs.extend(["ws2_32", "iphlpapi", "bcrypt"])
            ddsc.set_property("cmake_target_name", "vlink::ddsc")
            ddsc.set_property("cmake_target_aliases", ["vlink-ddsc"])
            transport_components.append("ddsc")

        if self.options.with_shm:
            shm = self.cpp_info.components["shm"]
            shm.libs = ["vlink-shm"]
            shm.requires = ["vlink", "iceoryx::iceoryx"]
            shm.defines = ["VLINK_SUPPORT_SHM"]
            if self.settings.os == "Windows":
                shm.system_libs.append("ws2_32")
            elif not self.options.shared and self.settings.compiler == "gcc":
                shm.exelinkflags.append("-Wl,--allow-multiple-definition")
            shm.set_property("cmake_target_name", "vlink::shm")
            shm.set_property("cmake_target_aliases", ["vlink-shm"])
            transport_components.append("shm")

        if self.options.with_c_api:
            c_api = self.cpp_info.components["c_api"]
            c_api.libs = ["vlink-c_api"]
            c_api.requires = list(transport_components)
            if not self.options.shared:
                c_api.defines.append("VLINK_C_API_LIBRARY_STATIC")
            c_api.set_property("cmake_target_name", "vlink::c_api")
            c_api.set_property("cmake_target_aliases", ["vlink-c_api"])

        if self.options.with_proxy:
            proxy_api = self.cpp_info.components["proxy_api"]
            proxy_api.libs = ["vlink-proxy_api"]
            proxy_api.requires = list(transport_components) + ["bitsery::bitsery"]
            proxy_api.defines = ["VLINK_ENABLE_PROXY"]
            if not self.options.shared:
                proxy_api.defines.append("VLINK_PROXY_API_LIBRARY_STATIC")
            proxy_api.set_property("cmake_target_name", "vlink::proxy_api")
            proxy_api.set_property("cmake_target_aliases", ["vlink-proxy_api"])

            proxy_server = self.cpp_info.components["proxy_server"]
            proxy_server.libs = ["vlink-proxy_server"]
            proxy_server.requires = list(transport_components) + ["proxy_api", "bitsery::bitsery", "argparse::argparse"]
            proxy_server.defines = ["VLINK_ENABLE_PROXY"]
            if not self.options.shared:
                proxy_server.defines.append("VLINK_PROXY_SERVER_LIBRARY_STATIC")
            proxy_server.set_property("cmake_target_name", "vlink::proxy_server")
            proxy_server.set_property("cmake_target_aliases", ["vlink-proxy_server", "vlink::proxy"])

        if self.options.with_launcher:
            launcher_api = self.cpp_info.components["launcher_api"]
            launcher_api.libs = ["vlink-launcher_api"]
            launcher_api.requires = list(transport_components) + ["argparse::argparse", "bitsery::bitsery"]
            launcher_api.defines = ["VLINK_ENABLE_LAUNCHER"]
            if not self.options.shared:
                launcher_api.defines.append("VLINK_LAUNCHER_API_LIBRARY_STATIC")
            launcher_api.set_property("cmake_target_name", "vlink::launcher_api")
            launcher_api.set_property("cmake_target_aliases", ["vlink-launcher_api"])

            launcher_server = self.cpp_info.components["launcher_server"]
            launcher_server.libs = ["vlink-launcher_server"]
            launcher_server_requires = list(transport_components) + [
                "launcher_api",
                "bitsery::bitsery",
                "tomlplusplus::tomlplusplus",
            ]
            if self.options.with_proxy:
                launcher_server_requires.append("proxy_server")
            if self.options.with_security:
                launcher_server_requires.append("openssl::crypto")
            launcher_server.requires = launcher_server_requires
            launcher_server.defines = ["VLINK_ENABLE_LAUNCHER"]
            if self.settings.os in ["Linux", "FreeBSD"]:
                launcher_server.system_libs.append("dl")
            elif self.settings.os == "Windows":
                launcher_server.system_libs.append("psapi")
            if not self.options.shared:
                launcher_server.defines.append("VLINK_LAUNCHER_SERVER_LIBRARY_STATIC")
            launcher_server.set_property("cmake_target_name", "vlink::launcher_server")
            launcher_server.set_property("cmake_target_aliases", ["vlink-launcher_server", "vlink::launcher"])

        if self._need_exprtk:
            exprtk_api = self.cpp_info.components["exprtk_api"]
            exprtk_api.libs = ["vlink-exprtk_api"]
            exprtk_api.requires = ["vlink", "exprtk::exprtk"]
            exprtk_api.defines = ["VLINK_ENABLE_EXPRTK"]
            if not self.options.shared:
                exprtk_api.defines.append("VLINK_EXPRTK_API_LIBRARY_STATIC")
            exprtk_api.set_property("cmake_target_name", "vlink::exprtk_api")
            exprtk_api.set_property("cmake_target_aliases", ["vlink-exprtk_api"])

        if self.options.with_cli or self.options.with_webviz:
            cli = self.cpp_info.components["cli"]
            cli.libs = []
            cli.requires = list(transport_components) + [
                "argparse::argparse",
                "protobuf::libprotobuf",
                "flatbuffers::flatbuffers",
            ]
            if self.options.with_webviz:
                cli.requires.append("asio::asio")
            if self._need_exprtk:
                cli.requires.append("exprtk_api")

        all_comp = self.cpp_info.components["all"]
        all_comp.libs = []
        all_comp.requires = list(transport_components)
        all_comp.set_property("cmake_target_name", "vlink::all")
        all_comp.set_property("cmake_target_aliases", ["vlink-all"])
