"""Generates the 'businessman, arms crossed, suit and tie' body for the mascot.

Model: Realistic Vision V5.1 (SD 1.5, CreativeML OpenRAIL-M: commercial use allowed)
+ LCM-LoRA (few steps on CPU) + sd-vae-ft-mse.
Usage: python gen_body.py OUT_DIR [N] [SEED0] [STEPS]
"""
import sys, os, torch
from diffusers import StableDiffusionPipeline, LCMScheduler, AutoencoderKL

out = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
seed0 = int(sys.argv[3]) if len(sys.argv) > 3 else 100
steps = int(sys.argv[4]) if len(sys.argv) > 4 else 6
os.makedirs(out, exist_ok=True)
torch.set_num_threads(os.cpu_count())

vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32)
pipe = StableDiffusionPipeline.from_pretrained(
    "SG161222/Realistic_Vision_V5.1_noVAE", vae=vae, torch_dtype=torch.float32,
    safety_checker=None, requires_safety_checker=False)
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5")
pipe.fuse_lora()

prompt = ("black suit jacket, businessman wearing a black blazer suit jacket over a white shirt and a light "
          "silver grey tie, arms crossed over his chest, waist up portrait, front view, corporate stock photo, "
          "black suit, black suit jacket, plain white background, studio lighting, sharp focus, high detail")
negative = ("shirt only, no jacket, rolled sleeves, white sleeves, black tie, cropped arms, extra fingers, "
            "deformed hands, text, watermark, logo, blurry, cartoon, painting, busy background, sunglasses, hat")

for i in range(n):
    g = torch.Generator().manual_seed(seed0 + i)
    img = pipe(prompt, negative_prompt=negative, num_inference_steps=steps, guidance_scale=2.0,
               width=512, height=768, generator=g).images[0]
    p = os.path.join(out, f"body_{seed0 + i}.png")
    img.save(p)
    print(p, flush=True)
