"""Generic football stills for demos (no real player, no club branding).
Same model stack as gen_body.py. Usage: python gen_scenes.py OUT_DIR
"""
import sys, os, torch
from diffusers import StableDiffusionPipeline, LCMScheduler, AutoencoderKL

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
torch.set_num_threads(os.cpu_count())
vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse", torch_dtype=torch.float32)
pipe = StableDiffusionPipeline.from_pretrained(
    "SG161222/Realistic_Vision_V5.1_noVAE", vae=vae, torch_dtype=torch.float32,
    safety_checker=None, requires_safety_checker=False)
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5")
pipe.fuse_lora()

NEG = "two balls, duplicate, american football, helmet, rugby, text, watermark, logo, letters, numbers, blurry, cartoon, deformed, extra limbs, sponsor"
SCENES = {
    "stadium_night": ("photo from the pitch of a huge soccer stadium at night, bright floodlights, green pitch, "
                      "packed crowd in the stands, cinematic, sharp, high detail", 512, 896, 31),
    "ball_grass": ("close up photo of one single white and black classic soccer ball lying on the green grass of a stadium pitch, "
                   "low angle, floodlights bokeh background, high detail, sharp focus", 512, 896, 21),
    "player_run": ("photo of a professional soccer player in a plain red jersey and red shorts dribbling a soccer ball "
                   "with his feet during a night match, european football, no helmet, stadium floodlights, "
                   "dynamic sports photography, telephoto",
                   512, 896, 13),
    "player_celebrate": ("photo of a professional soccer player in a plain blue jersey celebrating a goal "
                         "with arms wide open, european football, no helmet, stadium crowd behind, night match, "
                         "sports photography",
                         512, 896, 14),
    "trophy": ("product photo of a shiny golden football trophy cup, isolated on plain white background, "
               "studio light, high detail", 512, 768, 15),
}
only = sys.argv[2:] or list(SCENES)
for name in only:
    prompt, w, h, seed = SCENES[name]
    img = pipe(prompt, negative_prompt=NEG, num_inference_steps=6, guidance_scale=2.0, width=w, height=h,
               generator=torch.Generator().manual_seed(seed)).images[0]
    img.save(os.path.join(out, name + ".png"))
    print(name, flush=True)
