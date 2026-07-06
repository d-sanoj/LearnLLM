# img2img and inpainting notes

## img2img

1. Encode the input image with the VAE to latents `z0`.
2. Choose `strength` in (0, 1]. With `N` inference steps, skip the first `N − int(N × strength)` steps.
3. Add noise to `z0` up to the first remaining timestep with the forward process.
4. Denoise as usual with the new prompt.

Low strength (0.2–0.4) keeps composition and changes texture or style; high strength (0.7–0.9) keeps only rough layout. Strength 1.0 ignores the input image.

## Inpainting

Dedicated inpainting checkpoints have a U-Net with extra input channels: noisy latents (4), mask (1) and masked-image latents (4), 9 channels in total. A standard checkpoint can also inpaint by re-imposing the noised original outside the mask at every step, but blends less cleanly at the edges.

## Practical tips

- Mask edges: feather or dilate the mask a few pixels.
- Keep the same seed when comparing strengths.
- For outpainting, extend the canvas and inpaint the new border.
