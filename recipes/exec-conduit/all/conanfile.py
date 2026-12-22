from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.files import copy, get
from conan.tools.layout import basic_layout
import os

required_conan_version = ">=2.0"


class ExecConduitConan(ConanFile):
    name = "exec-conduit"
    description = (
        "Sender/receiver-native async channels, composable streams, and "
        "callback bridges for stdexec and C++26 std::execution"
    )
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/deretame/exec-conduit"
    topics = (
        "async",
        "p2300",
        "stdexec",
        "sender-receiver",
        "channels",
        "streams",
        "header-only",
    )
    package_type = "header-library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "use_std_execution": [True, False],
        "with_bridge": [True, False],
        "with_concurrentqueue": [True, False],
    }
    default_options = {
        "use_std_execution": False,
        "with_bridge": True,
        "with_concurrentqueue": False,
    }
    no_copy_source = True

    def layout(self):
        basic_layout(self, src_folder="src")

    def requirements(self):
        if not self.options.use_std_execution:
            self.requires("stdexec/0.11.0", transitive_headers=True)
        if self.options.with_bridge:
            self.requires("boost/1.88.0", transitive_headers=True)
        if self.options.with_concurrentqueue:
            self.requires("concurrentqueue/1.0.5", transitive_headers=True)

    def package_id(self):
        self.info.clear()

    def validate(self):
        check_min_cppstd(self, 26 if self.options.use_std_execution else 20)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def package(self):
        copy(
            self,
            "LICENSE",
            self.source_folder,
            os.path.join(self.package_folder, "licenses"),
        )
        copy(
            self,
            "*",
            os.path.join(self.source_folder, "include"),
            os.path.join(self.package_folder, "include"),
        )

    def package_info(self):
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []

        self.cpp_info.set_property("cmake_file_name", "exec-conduit")
        self.cpp_info.set_property("cmake_target_name", "exec_conduit::exec_conduit")

        self.cpp_info.defines = [
            f"EXEC_CONDUIT_USE_STD_EXECUTION={1 if self.options.use_std_execution else 0}",
            f"EXEC_CONDUIT_ENABLE_BRIDGE={1 if self.options.with_bridge else 0}",
            f"EXEC_CONDUIT_ENABLE_CONCURRENTQUEUE={1 if self.options.with_concurrentqueue else 0}",
        ]

        if not self.options.use_std_execution:
            self.cpp_info.requires.append("stdexec::stdexec")
        if self.options.with_bridge:
            self.cpp_info.requires.append("boost::headers")
        if self.options.with_concurrentqueue:
            self.cpp_info.requires.append("concurrentqueue::concurrentqueue")
