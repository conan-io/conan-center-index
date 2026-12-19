from conan import ConanFile
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, replace_in_file, rmdir, export_conandata_patches, apply_conandata_patches
from conan.tools.microsoft import is_msvc, is_msvc_static_runtime
from conan.tools.scm import Version
from conan.tools.system import package_manager
from conan.errors import ConanInvalidConfiguration
import os

required_conan_version = ">=2.0.6"


class wxWidgetsConan(ConanFile):
    name = "wxwidgets"
    description = "wxWidgets is a C++ library that lets developers create applications for Windows, macOS, " \
                  "Linux and other platforms with a single code base."
    topics = ("wxwidgets", "gui", "ui")
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://www.wxwidgets.org"
    license = "WxWindows-exception-3.1"
    settings = "os", "arch", "compiler", "build_type"

    package_type = "library"
    options = {"shared": [True, False],
               "fPIC": [True, False],
               "jpeg": ["libjpeg", "libjpeg-turbo", "mozjpeg"],
               "secretstore": [True, False],
               "aui": [True, False],
               "opengl": [True, False],
               "html": [True, False],
               "mediactrl": [True, False],
               "propgrid": [True, False],
               "debugreport": [True, False],
               "ribbon": [True, False],
               "richtext": [True, False],
               "sockets": [True, False],
               "stc": [True, False],
               "webview": [True, False],
               "xml": [True, False],
               "xrc": [True, False],
               "cairo": [True, False],
               "help": [True, False],
               "html_help": [True, False],
               "url": [True, False],
               "protocol": [True, False],
               "fs_inet": [True, False],
               "custom_enables": ["ANY"], # comma splitted list
               "custom_disables": ["ANY"]}
    default_options = {
               "shared": False,
               "fPIC": True,
               "jpeg": "libjpeg",
               "secretstore": True,
               "aui": True,
               "opengl": True,
               "html": True,
               "mediactrl": False,
               "propgrid": True,
               "debugreport": True,
               "ribbon": True,
               "richtext": True,
               "sockets": True,
               "stc": True,
               "webview": False,
               "xml": True,
               "xrc": True,
               "cairo": True,
               "help": True,
               "html_help": True,
               "url": True,
               "protocol": True,
               "fs_inet": True,
               "custom_enables": "",
               "custom_disables": ""
    }

    def export_sources(self):
        export_conandata_patches(self)

    def config_options(self):
        if self.settings.os == "Windows":
            self.options.rm_safe("fPIC")
        if self.settings.os != "Linux":
            self.options.rm_safe("cairo")
        # secretstore needs no extra dependency on macOS (Keychain, via the
        # Security framework already linked below) - only strip it where
        # wx doesn't support wxSecretStore without extra deps at all.
        if self.settings.os not in ("Linux", "Macos"):
            self.options.rm_safe("secretstore")

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")

    def system_requirements(self):
        if self.options.webview:
            # https://packages.debian.org/sid/libwebkit2gtk-4.1-dev
            apt = package_manager.Apt(self)
            apt.install(["libwebkit2gtk-4.1-dev",])

            # https://packages.fedoraproject.org/pkgs/webkitgtk/
            yum = package_manager.Yum(self)
            yum.install(["libwebkit2gtk-4.1-devel",])

    def build_requirements(self):
        self.tool_requires("ninja/[>=1.10.2 <2]")
        self.tool_requires("cmake/[>=3.17 <4]")
        self.tool_requires("gettext/[>=0.22 <1]")

    def requirements(self):
        if self.settings.os == "Linux":
            self.requires("xorg/system")
            if self.options.get_safe("cairo"):
                self.requires("cairo/[>=1.17.4 <2]")
            self.requires("gtk/[>=3.24 <4]")
            if self.options.get_safe("opengl", default=False):
                self.requires("opengl/system")
            self.requires("xkbcommon/[>=1.6.0 <2]")
            if self.options.mediactrl:
                self.requires("gstreamer/1.22.3")
                self.requires("gst-plugins-base/1.19.2")
            self.requires("libcurl/[>=7.78.0 <9]")

        if self.options.get_safe("secretstore") and self.settings.os == "Linux":
            self.requires("libsecret/[>=0.21.7 <1]")
        if self.options.jpeg == "libjpeg":
            self.requires("libjpeg/[>=9e]")
        elif self.options.jpeg == "libjpeg-turbo":
            self.requires("libjpeg-turbo/[>=3.0.2 <4]")
        elif self.options.jpeg == "mozjpeg":
            self.requires("mozjpeg/[>=4.1.5 <5]")

        self.requires("libpng/[>=1.6 <2]")
        self.requires("libtiff/[>=4.6.0 <5]")
        self.requires("zlib/[>=1.2.11 <2]")
        self.requires("expat/[>=2.6.2 <3]")
        self.requires("pcre2/10.42")
        self.requires("nanosvg/cci.20231025")
        if Version(self.version) >= "3.3.0":
            self.requires("libwebp/[>=1.6.0 <2]")
        if self.options.webview:
            self.requires("libsoup/3.6.6")

    def validate(self):
        if self.settings.os == "Linux":
            if not self.dependencies.direct_host["xkbcommon"].options.with_x11:
                raise ConanInvalidConfiguration("The 'with_x11' option for the 'xkbcommon' package must be enabled")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        self._patch_sources()

    def generate(self):
        tc = CMakeToolchain(self)

        # generic build options
        tc.cache_variables["wxBUILD_SHARED"] = self.options.shared
        tc.cache_variables["wxBUILD_SAMPLES"] = "OFF"
        tc.cache_variables["wxBUILD_TESTS"] = "OFF"
        tc.cache_variables["wxBUILD_DEMOS"] = "OFF"
        tc.cache_variables["wxBUILD_LOCALES"] = "ON"
        tc.cache_variables["wxBUILD_INSTALL"] = True
        if self.settings.compiler == "clang":
            tc.cache_variables["wxBUILD_PRECOMP"] = "OFF"

        # platform-specific options
        if is_msvc(self):
            tc.cache_variables["wxBUILD_USE_STATIC_RUNTIME"] = is_msvc_static_runtime(self)
            tc.cache_variables["wxBUILD_MSVC_MULTIPROC"] = True
        if self.settings.os == "Linux":
            tc.cache_variables["wxBUILD_TOOLKIT"] = "gtk3"
            tc.cache_variables["wxUSE_CAIRO"] = self.options.cairo
        # Disable some optional libraries that will otherwise lead to non-deterministic builds
        if self.settings.os != "Windows":
            tc.cache_variables["wxUSE_LIBSDL"] = "OFF"
            tc.cache_variables["wxUSE_LIBICONV"] = "OFF"
            tc.cache_variables["wxUSE_LIBNOTIFY"] = "OFF"
            tc.cache_variables["wxUSE_LIBMSPACK"] = "OFF"
            tc.cache_variables["wxUSE_LIBGNOMEVFS"] = "OFF"

        tc.cache_variables["wxUSE_LIBPNG"] = "sys"
        tc.cache_variables["wxUSE_LIBJPEG"] = "sys"
        tc.cache_variables["wxUSE_LIBTIFF"] = "sys"
        tc.cache_variables["wxUSE_ZLIB"] = "sys"
        tc.cache_variables["wxUSE_EXPAT"] = "sys"
        tc.cache_variables["wxUSE_REGEX"] = "sys"
        tc.cache_variables["wxUSE_NANOSVG"] = "sys"
        if Version(self.version) >= "3.3.0":
            tc.cache_variables["wxUSE_LIBWEBP"] = "sys"

        # wxWidgets features
        tc.cache_variables["wxUSE_SECRETSTORE"] = "ON" if self.options.get_safe("secretstore") else "OFF"

        # wxWidgets libraries
        tc.cache_variables["wxUSE_AUI"] = self.options.aui
        tc.cache_variables["wxUSE_OPENGL"] = self.options.get_safe("opengl", default=False)
        tc.cache_variables["wxUSE_HTML"] = self.options.html
        tc.cache_variables["wxUSE_MEDIACTRL"] = self.options.mediactrl
        tc.cache_variables["wxUSE_PROPGRID"] = self.options.propgrid
        tc.cache_variables["wxUSE_DEBUGREPORT"] = self.options.debugreport
        tc.cache_variables["wxUSE_RIBBON"] = self.options.ribbon
        tc.cache_variables["wxUSE_RICHTEXT"] = self.options.richtext
        tc.cache_variables["wxUSE_SOCKETS"] = self.options.sockets
        tc.cache_variables["wxUSE_STC"] = self.options.stc
        tc.cache_variables["wxUSE_WEBVIEW"] = self.options.webview
        tc.cache_variables["wxUSE_XML"] = self.options.xml
        tc.cache_variables["wxUSE_XRC"] = self.options.xrc
        tc.cache_variables["wxUSE_HELP"] = self.options.help
        tc.cache_variables["wxUSE_WXHTML_HELP"] = self.options.html_help
        tc.cache_variables["wxUSE_URL"] = self.options.url
        tc.cache_variables["wxUSE_PROTOCOL"] = self.options.protocol
        tc.cache_variables["wxUSE_FS_INET"] = self.options.fs_inet
        tc.cache_variables["CMAKE_CONFIGURATION_TYPES"] = "Debug;Release;RelWithDebInfo;MinSizeRel"
        tc.cache_variables["CMAKE_POLICY_DEFAULT_CMP0077"] = "NEW"
        if self.settings.os == "Linux":
            tc.cache_variables["XKBCOMMON_FOUND"] = True
        for item in str(self.options.custom_enables).split(","):
            if len(item) > 0:
                tc.cache_variables[item] = True
        for item in str(self.options.custom_disables).split(","):
            if len(item) > 0:
                tc.cache_variables[item] = False
        tc.generate()

        deps = CMakeDeps(self)
        deps.set_property("expat", "cmake_file_name", "EXPAT")
        deps.set_property("expat", "cmake_target_name", "EXPAT")
        deps.set_property("nanosvg", "cmake_file_name", "NanoSVG")
        deps.set_property("nanosvg", "cmake_target_name", "NanoSVG::nanosvg")
        if self.settings.os == "Linux":
            deps.set_property("gtk", "cmake_file_name", "GTK3")
            deps.set_property("xkbcommon", "cmake_file_name", "XKBCommon")
            deps.set_property("xkbcommon", "cmake_additional_variables_prefixes", ["XKBCOMMON",])
        if self.options.get_safe("secretstore") and self.settings.os == "Linux":
            deps.set_property("libsecret", "cmake_file_name", "LIBSECRET")
        if self.options.webview:
            deps.set_property("libsoup", "cmake_file_name", "LIBSOUP")
        deps.generate()

    def _patch_sources(self):
        apply_conandata_patches(self)
        # Don't change library names when cross-compiling
        replace_in_file(self, os.path.join(self.source_folder, "build", "cmake", "functions.cmake"),
                        'set(cross_target "-${CMAKE_SYSTEM_NAME}")',
                        'set(cross_target)')
        # Don't override Conan's toolchain
        replace_in_file(self, os.path.join(self.source_folder, "CMakeLists.txt"),
                        "CMAKE_OSX_DEPLOYMENT_TARGET",
                        "CMAKE_OSX_DEPLOYMENT_TARGET_IGNORED")

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, pattern="licence.txt",
             src=os.path.join(self.source_folder, "docs"),
             dst=os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        # remove cmake files
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        # copy setup.h
        copy(self, pattern="*setup.h",
             src=os.path.join(self.build_folder, "lib"),
             dst=os.path.join(self.package_folder, "include", "wx"),
             keep_path=False)

        if self.settings.os == "Windows":
            # copy wxrc.exe
            copy(self, pattern="*",
                 src=os.path.join(self.build_folder, "bin"),
                 dst=os.path.join(self.package_folder, "bin"),
                 keep_path=False)
        else:
            # make relative symlink
            bin_dir = os.path.join(self.package_folder, "bin")
            for x in os.listdir(bin_dir):
                filename = os.path.join(bin_dir, x)
                if os.path.islink(filename):
                    target = os.readlink(filename)
                    if os.path.isabs(target):
                        rel = os.path.relpath(target, bin_dir)
                        os.remove(filename)
                        os.symlink(rel, filename)

    def package_info(self):
        self.cpp_info.set_property("cmake_find_mode", "both")
        self.cpp_info.set_property("cmake_file_name", "wxWidgets")
        self.cpp_info.set_property("cmake_target_name", "wxWidgets::wxWidgets")
        self.cpp_info.set_property("pkg_config_name", "wxwidgets")
        self.conf_info.define("user.wxwidgets:locales", os.path.join(self.package_folder, "share", "locale"))

        _version = Version(self.version)
        version_suffix_major_minor = f"-{_version.major}.{_version.minor}"

        # wx no longer uses a debug suffix for non-windows platforms from 3.1.3 onwards
        use_debug_suffix = False
        if self.settings.build_type == "Debug" and self.settings.os == "Windows":
            use_debug_suffix = True

        debug = "d" if use_debug_suffix else ""

        if self.settings.os == "Linux":
            prefix = "wx_"
            toolkit = "gtk3"
            version = ""
            suffix = version_suffix_major_minor
        elif self.settings.os == "Macos":
            prefix = "wx_"
            toolkit = "osx_cocoa"
            version = ""
            suffix = version_suffix_major_minor
        elif self.settings.os == "Windows":
            toolkit = "msw"
            prefix = "wx"
            version = f"{_version.major}{_version.minor}"
            suffix = ""

        def base_library_pattern(library):
            return "{prefix}base{version}u{debug}_%s{suffix}" % library

        def library_pattern(library):
            return "{prefix}{toolkit}{version}u{debug}_%s{suffix}" % library

        libs = []
        libs.append("{prefix}base{version}u{debug}{suffix}")
        libs.append(library_pattern("core"))
        libs.append(library_pattern("adv"))
        if self.options.sockets:
            libs.append(base_library_pattern("net"))
        if self.options.xml:
            libs.append(base_library_pattern("xml"))
        if self.options.aui:
            libs.append(library_pattern("aui"))
        if self.options.get_safe("opengl", default=False):
            libs.append(library_pattern("gl"))
        if self.options.html:
            libs.append(library_pattern("html"))
        if self.options.mediactrl:
            libs.append(library_pattern("media"))
        if self.options.propgrid:
            libs.append(library_pattern("propgrid"))
        if self.options.debugreport:
            libs.append(library_pattern("qa"))
        if self.options.ribbon:
            libs.append(library_pattern("ribbon"))
        if self.options.richtext:
            libs.append(library_pattern("richtext"))
        if self.options.stc:
            if not self.options.shared:
                scintilla_suffix = "{debug}" if self.settings.os == "Windows" else "{suffix}"
                libs.append("wxscintilla" + scintilla_suffix)
                if Version(self.version) >= "3.3.0":
                    libs.append("wxlexilla" + scintilla_suffix)
            libs.append(library_pattern("stc"))
        if self.options.webview:
            libs.append(library_pattern("webview"))
        if self.options.xrc:
            libs.append(library_pattern("xrc"))
        for lib in reversed(libs):
            self.cpp_info.libs.append(lib.format(prefix=prefix,
                                                 toolkit=toolkit,
                                                 version=version,
                                                 debug=debug,
                                                 suffix=suffix))

        self.cpp_info.defines.append("wxUSE_GUI=1")
        if self.settings.build_type == "Debug":
            self.cpp_info.defines.append("__WXDEBUG__")
        if self.options.shared:
            self.cpp_info.defines.append("WXUSINGDLL")
        if self.settings.os == "Linux":
            self.cpp_info.defines.append("__WXGTK__")
            self.cpp_info.system_libs.extend(["dl", "pthread", "SM"])
        elif self.settings.os == "Macos":
            self.cpp_info.defines.extend(["__WXMAC__", "__WXOSX__", "__WXOSX_COCOA__"])
            for framework in ["Carbon",
                              "Cocoa",
                              "AudioToolbox",
                              "OpenGL",
                              "AppKit",
                              "AVKit",
                              "AVFoundation",
                              "Foundation",
                              "IOKit",
                              "ApplicationServices",
                              "CoreFoundation",
                              "CoreText",
                              "CoreGraphics",
                              "CoreServices",
                              "CoreMedia",
                              "CFNetwork",
                              "Security",
                              "ImageIO",
                              "System",
                              "WebKit",
                              "QuartzCore"]:
                self.cpp_info.frameworks.append(framework)
        elif self.settings.os == "Windows":
            # see cmake/init.cmake
            compiler_prefix = {"Visual Studio": "vc",
                               "msvc": "vc",
                               "gcc": "gcc",
                               "clang": "clang"}.get(str(self.settings.compiler))

            if Version(self.version) >= "3.4.0" and is_msvc(self):
                # wx >= 3.4.0 detects MSVC ARM64 via CMAKE_CXX_COMPILER_ARCHITECTURE_ID
                arch_suffix = {"x86": "",
                               "x86_64": "_x64",
                               "armv8": "_arm64"}.get(str(self.settings.arch), "")
            else:
                # wx < 3.4.0 (and non-MSVC compilers) fall back to "x64" for all
                # 64-bit targets (incl. ARM64)
                arch_suffix = "_x64" if self.settings.arch in ["x86_64", "armv8"] else ""
            lib_suffix = "_dll" if self.options.shared else "_lib"
            basedir = f"{compiler_prefix}{arch_suffix}{lib_suffix}"
            libdir = os.path.join("lib", basedir)
            self.cpp_info.bindirs.append(libdir)
            self.cpp_info.libdirs.append(libdir)
            self.cpp_info.defines.append("__WXMSW__")
            # disable annoying auto-linking
            self.cpp_info.defines.extend(["wxNO_NET_LIB",
                                          "wxNO_XML_LIB",
                                          "wxNO_REGEX_LIB",
                                          "wxNO_ZLIB_LIB",
                                          "wxNO_JPEG_LIB",
                                          "wxNO_PNG_LIB",
                                          "wxNO_TIFF_LIB",
                                          "wxNO_ADV_LIB",
                                          "wxNO_HTML_LIB",
                                          "wxNO_GL_LIB",
                                          "wxNO_QA_LIB",
                                          "wxNO_XRC_LIB",
                                          "wxNO_AUI_LIB",
                                          "wxNO_PROPGRID_LIB",
                                          "wxNO_RIBBON_LIB",
                                          "wxNO_RICHTEXT_LIB",
                                          "wxNO_MEDIA_LIB",
                                          "wxNO_STC_LIB",
                                          "wxNO_WEBVIEW_LIB"])
            if Version(self.version) >= "3.3.0":
                self.cpp_info.defines.append("wxNO_WEBP_LIB")
            self.cpp_info.system_libs.extend(["kernel32",
                                              "user32",
                                              "gdi32",
                                              "comdlg32",
                                              "winspool",
                                              "shell32",
                                              "comctl32",
                                              "ole32",
                                              "oleaut32",
                                              "imm32",
                                              "uuid",
                                              "wininet",
                                              "rpcrt4",
                                              "winmm",
                                              "advapi32",
                                              "msimg32",
                                              "opengl32",
                                              "ws2_32",
                                              "wsock32"])
            # Link a few libraries that are needed when using gcc on windows
            if self.settings.compiler == "gcc":
                self.cpp_info.system_libs.extend(["uxtheme",
                                                  "version",
                                                  "shlwapi",
                                                  "oleacc"])
        if is_msvc(self):
            self.cpp_info.includedirs.append(os.path.join("include", "msvc"))
        elif self.settings.os == "Windows" and self.settings.compiler == "gcc":
            # INFO: Upstream does not export include/wx for gcc on Windows
            pass
        else:
            include_path = os.path.join("include", f"wx{version_suffix_major_minor}")
            self.cpp_info.includedirs = [include_path] + self.cpp_info.includedirs
