'use client';

import { createElement, forwardRef, useEffect } from 'react';

export const MonsterOffice = forwardRef(function MonsterOffice({
  type = 'moss',
  state = 'default',
  size = 64,
  paused = false,
  className,
  style,
  ...props
}, ref) {
  // Upgrade after hydration so the server and the first client render agree.
  useEffect(() => {
    void import('./dist/3d/element.js');
  }, []);

  const turntable = state === 'turntable';
  const width = typeof size === 'string' && /^\d+(\.\d+)?$/.test(size) ? Number(size) : size;
  return createElement('monster-avatar-3d', {
    ...props,
    ref,
    class: className,
    type,
    state: state === 'default' ? 'idle' : state,
    size: String(size),
    inline: turntable ? undefined : '',
    framing: turntable ? 'portrait' : undefined,
    paused: paused ? '' : undefined,
    style: { display: 'inline-block', width, aspectRatio: '1', verticalAlign: 'middle', ...style },
  });
});
