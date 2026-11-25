"""Cross-check manifest internal dataset and lineage fingerprint consistency."""
from __future__ import annotations

class DatasetManifestConsistencyError(ValueError): pass

def validate_dataset_manifest_consistency(manifest):
 if not isinstance(manifest,dict): raise DatasetManifestConsistencyError("manifest must object")
 assembly=manifest.get("assembly"); integrity=manifest.get("integrity"); lineage=manifest.get("lineage")
 if not all(isinstance(x,dict) for x in (assembly,integrity)): raise DatasetManifestConsistencyError("assembly and integrity reports required")
 fingerprint=assembly.get("fingerprint_sha256")
 if not isinstance(fingerprint,str) or len(fingerprint)!=64: raise DatasetManifestConsistencyError("assembly fingerprint invalid")
 if integrity.get("accepted") is not True: raise DatasetManifestConsistencyError("integrity report not accepted")
 rows=assembly.get("rows")
 if not isinstance(rows,int) or rows<1: raise DatasetManifestConsistencyError("row count invalid")
 if integrity.get("rows")!=rows: raise DatasetManifestConsistencyError("row count mismatch")
 if lineage is not None:
  if not isinstance(lineage,dict) or lineage.get("dataset_fingerprint")!=fingerprint: raise DatasetManifestConsistencyError("lineage fingerprint mismatch")
 return {"consistent":True,"rows":rows,"fingerprint_sha256":fingerprint,"lineage_present":lineage is not None}
