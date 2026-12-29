use std::ffi::CStr;
use std::fs::File;
use std::io::BufReader;
use std::path::PathBuf;

use librsync::Error as LibrsyncError;
use librsync::SignatureType;
use librsync::whole::delta as librsync_delta;
use librsync::whole::patch as librsync_patch;
use librsync::whole::signature_with_options as librsync_signature;
use pyo3::exceptions::PyOSError;
use pyo3::prelude::*;

fn librsync_version() -> &'static str {
    // SAFETY: `rs_librsync_version` is a static NUL-terminated ASCII string in librsync.
    let raw = unsafe { CStr::from_ptr(&raw const librsync_sys::rs_librsync_version) }
        .to_str()
        .expect("rs_librsync_version is valid UTF-8");
    raw.strip_prefix("librsync ").unwrap_or(raw)
}

fn librsync_to_py_error(err: LibrsyncError) -> PyErr {
    PyOSError::new_err(err.to_string())
}

/// Compute the librsync signature of `data_file_path` and write it to `signature_file_path`.
///
/// Returns the number of bytes written to the signature file.
#[pyfunction]
#[pyo3(signature = (data_file_path, signature_file_path, block_len = 1024, strong_len = 8))]
fn signature(
    py: Python<'_>,
    data_file_path: PathBuf,
    signature_file_path: PathBuf,
    block_len: usize,
    strong_len: usize,
) -> PyResult<u64> {
    py.detach(move || {
        let data_file = File::open(data_file_path)?;
        let mut data_file = BufReader::new(data_file);
        let mut signature_file = File::create(signature_file_path)?;
        librsync_signature(
            &mut data_file,
            &mut signature_file,
            block_len,
            strong_len,
            SignatureType::MD4,
        )
        .map_err(librsync_to_py_error)
    })
}

/// Compute the librsync delta between `data_file_path` and `signature_file_path`, writing to `delta_file_path`.
///
/// Returns the number of bytes written to the delta file.
#[pyfunction]
fn delta(
    py: Python<'_>,
    data_file_path: PathBuf,
    signature_file_path: PathBuf,
    delta_file_path: PathBuf,
) -> PyResult<u64> {
    py.detach(move || {
        let mut data_file = File::open(data_file_path)?;
        let mut signature_file = File::open(signature_file_path)?;
        let mut delta_file = File::create(delta_file_path)?;
        librsync_delta(&mut data_file, &mut signature_file, &mut delta_file)
            .map_err(librsync_to_py_error)
    })
}

/// Apply `delta_file_path` to `base_file_path` and write the reconstructed output to `result_file_path`.
///
/// Returns the number of bytes written to the result file.
#[pyfunction]
fn patch(
    py: Python<'_>,
    base_file_path: PathBuf,
    delta_file_path: PathBuf,
    result_file_path: PathBuf,
) -> PyResult<u64> {
    py.detach(move || {
        let mut base_file = File::open(base_file_path)?;
        let mut delta_file = File::open(delta_file_path)?;
        let mut result_file = File::create(result_file_path)?;
        librsync_patch(&mut base_file, &mut delta_file, &mut result_file)
            .map_err(librsync_to_py_error)
    })
}

/// A Python module implemented in Rust wrapping librsync.
#[pymodule]
mod _simple_rsync {
    use pyo3::prelude::*;

    #[pymodule_export]
    use super::delta;
    #[pymodule_export]
    use super::patch;
    #[pymodule_export]
    use super::signature;

    #[pymodule_init]
    fn init(m: &Bound<'_, PyModule>) -> PyResult<()> {
        m.add("__version__", env!("CARGO_PKG_VERSION"))?;
        m.add("LIBRSYNC_VERSION", super::librsync_version())?;
        Ok(())
    }
}
