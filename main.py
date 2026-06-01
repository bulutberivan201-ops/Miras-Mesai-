import discord
from discord.ext import commands
from datetime import datetime

# ==================== AYARLAR KISMI ====================
# Tırnak işaretlerinin içini silip kendi bilgilerini yaz reis

DISCORD_BOT_TOKEN = 'MTUxMTAyNzAyMjQ4MjE0NTMwMA.Gqnmb-.2fbK1w5172dpgmb0ayG94p5RzVd1T4K98zd6co'
BUTON_KANAL_ID = 1511027062482145300
MESAİ_LOG_KANAL_ID = 1511027062482145300

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="/", intents=intents)

# Aktif mesaileri hafızada tutmak için sözlük
aktif_mesailer = {}

# Butonların Tasarımı ve Çalışma Mantığı
class MesaiButonlari(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # Bot kapansa bile butonlar 7/24 aktif kalır

    # 🟢 MESAİ GİRİŞ BUTONU
    @discord.ui.button(label="Mesai Giriş", style=discord.ButtonStyle.success, custom_id="mesai_giris", emoji="🟢")
    async def giris_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = interaction.user.id
        
        if user_id in aktif_mesailer:
            await interaction.response.send_message("Zaten aktif bir mesainiz bulunuyor!", ephemeral=True)
            return
            
        giris_zamani = datetime.now()
        aktif_mesailer[user_id] = giris_zamani
        
        # Sadece tıklayan kişinin göreceği gizli onay mesajı
        await interaction.response.send_message(f"Mesainiz başladı! Başarılar. Saat: {giris_zamani.strftime('%H:%M')}", ephemeral=True)
        
        # Log kanalına şık bir embed gönderir
        log_kanali = bot.get_channel(MESAİ_LOG_KANAL_ID)
        if log_kanali:
            embed = discord.Embed(title="🟢 Mesai Başladı", color=discord.Color.green())
            embed.add_field(name="Personel", value=interaction.user.mention, inline=False)
            embed.add_field(name="Giriş Saati", value=giris_zamani.strftime("%d/%m/%Y - %H:%M:%S"), inline=False)
            embed.set_thumbnail(url=interaction.user.display_avatar.url)
            await log_kanali.send(embed=embed)

    # 🔴 MESAİ ÇIKIŞ BUTONU
    @discord.ui.button(label="Mesai Çıkış", style=discord.ButtonStyle.danger, custom_id="mesai_cikis", emoji="🔴")
    async def cikis_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = interaction.user.id
        
        if user_id not in aktif_mesailer:
            await interaction.response.send_message("Aktif bir mesainiz bulunamadı! Önce giriş yapmalısınız.", ephemeral=True)
            return
            
        giris_zamani = aktif_mesailer[user_id]
        cikis_zamani = datetime.now()
        
        # Süreyi Saat ve Dakika olarak hesaplama
        gecen_sure = cikis_zamani - giris_zamani
        toplam_saniye = int(gecen_sure.total_seconds())
        saat = toplam_saniye // 3600
        dakika = (toplam_saniye % 3600) // 60
        
        del aktif_mesailer[user_id]
        
        await interaction.response.send_message(f"Mesainiz bitirildi! Toplam süre: {saat} saat, {dakika} dakika.", ephemeral=True)
        
        # Log kanalına detaylı rapor gönderir
        log_kanali = bot.get_channel(MESAİ_LOG_KANAL_ID)
        if log_kanali:
            embed = discord.Embed(title="🔴 Mesai Bitti", color=discord.Color.red())
            embed.add_field(name="Personel", value=interaction.user.mention, inline=False)
            embed.add_field(name="Giriş Saati", value=giris_zamani.strftime("%H:%M:%S"), inline=True)
            embed.add_field(name="Çıkış Saati", value=cikis_zamani.strftime("%H:%M:%S"), inline=True)
            embed.add_field(name="Toplam Çalışma", value=f"⏱️ {saat} Saat {dakika} Dakika", inline=False)
            embed.set_thumbnail(url=interaction.user.display_avatar.url)
            await log_kanali.send(embed=embed)

@bot.event
async def on_ready():
    print(f'{bot.user.name} başarıyla aktif edildi!')
    
    # Butonların kalıcı (persistent) olması için bota görünümü kaydediyoruz
    bot.add_view(MesaiButonlari())
    
    # Belirttiğin kanala butonlu arayüzü otomatik atar (Eğer kanal boşsa)
    buton_kanali = bot.get_channel(BUTON_KANAL_ID)
    if buton_kanali:
        sayac = 0
        async for _ in buton_kanali.history(limit=5):
            sayac += 1
            
        if sayac == 0:
            embed = discord.Embed(
                title="💼 MESAİ SİSTEMİ", 
                description="Mesaiye başlarken **Mesai Giriş** butonuna, bitirdiğinizde **Mesai Çıkış** butonuna tıklayınız.", 
                color=discord.Color.blue()
            )
            await buton_kanali.send(embed=embed, view=MesaiButonlari())

bot.run(DISCORD_BOT_TOKEN)
