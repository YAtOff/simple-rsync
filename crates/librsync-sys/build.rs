use std::path::PathBuf;

fn main() {
    println!("cargo:rerun-if-changed=librsync/CMakeLists.txt");
    println!("cargo:rerun-if-changed=librsync/cmake");
    println!("cargo:rerun-if-changed=librsync/src");

    let mut cfg = cmake::Config::new("librsync");
    cfg.profile("Release")
        .pic(true)
        .define("BUILD_SHARED_LIBS", "OFF")
        .define("BUILD_RDIFF", "OFF")
        .define("ENABLE_TRACE", "OFF")
        .define("ENABLE_COMPRESSION", "OFF")
        .define("USE_LIBB2", "OFF")
        .define("CMAKE_POLICY_VERSION_MINIMUM", "3.5")
        .build_target("rsync");

    let dst = cfg.build();
    let build_dir: PathBuf = dst.join("build");

    // Single-config generators (Make/Ninja) output directly in `build/`;
    // multi-config generators (MSVC/Xcode) output in `build/Release/`.
    println!("cargo:rustc-link-search=native={}", build_dir.display());
    println!(
        "cargo:rustc-link-search=native={}",
        build_dir.join("Release").display()
    );
    println!("cargo:rustc-link-lib=static=rsync");
}
