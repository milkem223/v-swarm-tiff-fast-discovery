"""Create review candidate only from the pinned upstream blob."""
from pathlib import Path
import hashlib, sys
baseline=Path(sys.argv[1])
data=baseline.read_bytes()
assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()=='febff44a4a0cc9725307359e190aa0bdbe3f347a'
s=data.decode()
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new,1)
replace('    labeled_ratio: float = 0.0','    labeled_ratio: float = 0.0\n    discovery_image_dtype: Optional[str] = None\n    discovery_image_shape: Optional[Tuple[int, ...]] = None')
replace('    split_lookup: Dict[str, str],\n)', '    split_lookup: Dict[str, str],\n    fast_discovery: bool = False,\n)')
replace('    # Read shape from image\n    sample_data = images.read(str(img_path))\n    shape = sample_data.shape', '''    # The opt-in path reads metadata only, then validates at actual decode.
    discovery_image_dtype = None
    if fast_discovery:
        with images.open(str(img_path)) as source:
            shape = tuple(source.shape)
            if tuple(source.axes) not in (('y', 'x'), ('z', 'y', 'x')):
                raise ValueError(f"Fast discovery requires scalar 2D/3D TIFF: {img_path}")
            discovery_image_dtype = str(source.dtype)
    else:
        sample_data = images.read(str(img_path))
        shape = sample_data.shape''')
replace('        labeled_ratio=labeled_ratio,','        labeled_ratio=labeled_ratio,\n        discovery_image_dtype=discovery_image_dtype,\n        discovery_image_shape=shape if fast_discovery else None,')
replace('    num_workers: int = 4,\n)', '    num_workers: int = 4,\n    fast_discovery: bool = False,\n)')
replace('                split_lookup,\n', '                split_lookup,\n                fast_discovery,\n')
replace('        # Resize if needed\n', '''        if sample.discovery_image_dtype is not None:
            if (image_data.shape != sample.discovery_image_shape
                    or str(image_data.dtype) != sample.discovery_image_dtype):
                raise ValueError("Decoded image disagrees with discovery metadata")
            if label_data.shape != image_data.shape:
                raise ValueError("Image and label shapes disagree")

        # Resize if needed
''')
replace('    args = parser.parse_args()', '''    parser.add_argument(
        '--fast-discovery', action='store_true',
        help='Read scalar TIFF image metadata without decoding until write; requires fresh output',
    )
    args = parser.parse_args()
    if args.fast_discovery and (args.output.exists() or args.output.is_symlink()):
        parser.error('--fast-discovery requires a fresh output directory')''')
replace('    samples = discover_samples(args.source, splits_json, num_workers=args.num_workers)', '''    samples = discover_samples(
        args.source, splits_json, num_workers=args.num_workers, fast_discovery=args.fast_discovery
    )''')
replace('    sample_data = images.read(str(samples[0].image_path))\n    dtype = str(sample_data.dtype)', '''    if args.fast_discovery:
        dtype = samples[0].discovery_image_dtype
    else:
        sample_data = images.read(str(samples[0].image_path))
        dtype = str(sample_data.dtype)''')
replace('    if errors:\n        logger.warning', '''    if errors:
        if args.fast_discovery:
            raise RuntimeError(
                f"{len(errors)} samples failed during writing; incomplete output, no mapping published"
            )
        logger.warning''')
Path(sys.argv[2]).write_text(s)
