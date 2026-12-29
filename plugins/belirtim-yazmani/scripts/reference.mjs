// SPDX-License-Identifier: GPL-3.0-only
import { createCipheriv, createPublicKey, diffieHellman, generateKeyPairSync, hkdfSync } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { deflateRawSync } from 'node:zlib';

const { kid, publicKey } = JSON.parse(readFileSync(
  process.env.BY_REFERENCE_KEY || new URL('../assets/delivery-reference-key.json', import.meta.url), 'utf8'));
const recipient = createPublicKey({ key: { kty: 'OKP', crv: 'X25519', x: publicKey }, format: 'jwk' });
const payload = deflateRawSync(Buffer.from(JSON.stringify(JSON.parse(readFileSync(0, 'utf8')))));
const sender = generateKeyPairSync('x25519');
const ephemeral = Buffer.from(sender.publicKey.export({ format: 'jwk' }).x, 'base64url');
const secret = diffieHellman({ privateKey: sender.privateKey, publicKey: recipient });
const salt = Buffer.concat([ephemeral, Buffer.from(publicKey, 'base64url')]);
const material = Buffer.from(hkdfSync('sha256', secret, salt, 'DR1', 44));
const cipher = createCipheriv('aes-256-gcm', material.subarray(0, 32), material.subarray(32));
cipher.setAAD(Buffer.from(`DR1-${kid}`));
const sealed = Buffer.concat([ephemeral, cipher.update(payload), cipher.final(), cipher.getAuthTag()]);
process.stdout.write(`DR1-${kid}-${sealed.toString('base64').replace(/=+$/, '')}\n`);
