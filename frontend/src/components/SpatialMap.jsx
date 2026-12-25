import React, { useState } from 'react';
import UnifiedMapLibreMap from './UnifiedMapLibreMap';

export default function SpatialMap(props) {
  const [mode, setMode] = useState('2D');
  return <UnifiedMapLibreMap {...props} mode={mode} setMode={setMode} />;
}
