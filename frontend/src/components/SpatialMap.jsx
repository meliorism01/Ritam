import React, { useState } from 'react';
import UnifiedMapLibreMap from './UnifiedMapLibreMap';

export default function SpatialMap({ mode: externalMode, setMode: externalSetMode, ...props }) {
  const [internalMode, setInternalMode] = useState('2D');
  const mode = externalMode ?? internalMode;
  const setMode = externalSetMode ?? setInternalMode;
  return <UnifiedMapLibreMap {...props} mode={mode} setMode={setMode} />;
}
