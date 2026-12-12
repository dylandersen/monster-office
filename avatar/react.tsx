'use client';

import { createElement, forwardRef, type HTMLAttributes } from 'react';
import './index.js';

export type BotAvatarType =
  | 'moss' | 'pip' | 'nori' | 'mallow' | 'orbit' | 'dumpling'
  | 'fig' | 'pebble' | 'ripple' | 'dot' | 'nova' | 'truffle'
  | 'taffy' | 'kelp' | 'wisp' | 'puddle' | 'fizz' | 'bramble'
  | 'crumb' | 'inky' | 'beacon' | 'sorbet' | 'scallop' | 'eclipse'
  | 'bloom' | 'boba' | 'flit' | 'pinch' | 'miso' | 'lumen';

export type BotAvatarProps = HTMLAttributes<HTMLElement> & {
  type?: BotAvatarType;
  state?: 'default' | 'thinking' | 'working' | 'sleeping';
  size?: number | string;
  inline?: boolean;
  paused?: boolean;
};

export const BotAvatar = forwardRef<HTMLElement, BotAvatarProps>(
  function BotAvatar({
    type = 'moss',
    state = 'default',
    size = 64,
    inline = false,
    paused = false,
    ...props
  }, ref) {
    return createElement('bot-avatar', {
      ...props,
      ref,
      type,
      state,
      size: String(size),
      inline: inline ? '' : undefined,
      paused: paused ? '' : undefined,
    });
  },
);
