import { 
  User, 
  Bell, 
  Palette, 
  Globe, 
  Shield, 
  Download,
  Moon,
  Sun,
  Monitor
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Switch } from '@/components/ui/switch';
import { Label } from '@/components/ui/label';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Separator } from '@/components/ui/separator';
import { useTheme } from '@/contexts/ThemeContext';
import { useLanguage } from '@/contexts/LanguageContext';
import { cn } from '@/lib/utils';

export function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const { language, setLanguage, dir } = useLanguage();

  return (
    <div className="space-y-6 p-6" dir={dir}>
      {/* Header */}
      <div>
        <h1 className="text-3xl font-light tracking-tight">
          {language === 'ar' ? 'الإعدادات' : 'Paramètres'}
        </h1>
        <p className="text-muted-foreground mt-1">
          {language === 'ar' 
            ? 'تخصيص تجربتك وتفضيلاتك' 
            : 'Personnalisez votre expérience et vos préférences'}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Settings */}
        <div className="lg:col-span-2 space-y-6">
          {/* Appearance */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Palette className="w-5 h-5" />
                {language === 'ar' ? 'المظهر' : 'Apparence'}
              </CardTitle>
              <CardDescription>
                {language === 'ar' 
                  ? 'اختر مظهرك المفضل' 
                  : 'Choisissez votre thème préféré'}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <RadioGroup 
                value={theme} 
                onValueChange={(v) => setTheme(v as 'light' | 'dark' | 'system')}
                className="grid grid-cols-3 gap-4"
              >
                <div>
                  <RadioGroupItem value="light" id="light" className="peer sr-only" />
                  <Label
                    htmlFor="light"
                    className={cn(
                      "flex flex-col items-center justify-between rounded-xl border-2 border-muted bg-popover p-4 hover:bg-accent hover:text-accent-foreground peer-data-[state=checked]:border-teal-500",
                      theme === 'light' && "border-teal-500"
                    )}
                  >
                    <Sun className="mb-3 h-6 w-6" />
                    {language === 'ar' ? 'فاتح' : 'Clair'}
                  </Label>
                </div>
                <div>
                  <RadioGroupItem value="dark" id="dark" className="peer sr-only" />
                  <Label
                    htmlFor="dark"
                    className={cn(
                      "flex flex-col items-center justify-between rounded-xl border-2 border-muted bg-popover p-4 hover:bg-accent hover:text-accent-foreground peer-data-[state=checked]:border-teal-500",
                      theme === 'dark' && "border-teal-500"
                    )}
                  >
                    <Moon className="mb-3 h-6 w-6" />
                    {language === 'ar' ? 'داكن' : 'Sombre'}
                  </Label>
                </div>
                <div>
                  <RadioGroupItem value="system" id="system" className="peer sr-only" />
                  <Label
                    htmlFor="system"
                    className={cn(
                      "flex flex-col items-center justify-between rounded-xl border-2 border-muted bg-popover p-4 hover:bg-accent hover:text-accent-foreground peer-data-[state=checked]:border-teal-500",
                      theme === 'system' && "border-teal-500"
                    )}
                  >
                    <Monitor className="mb-3 h-6 w-6" />
                    {language === 'ar' ? 'النظام' : 'Système'}
                  </Label>
                </div>
              </RadioGroup>
            </CardContent>
          </Card>

          {/* Language */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Globe className="w-5 h-5" />
                {language === 'ar' ? 'اللغة' : 'Langue'}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <RadioGroup 
                value={language} 
                onValueChange={(v) => setLanguage(v as 'fr' | 'ar' | 'en')}
                className="space-y-3"
              >
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="fr" id="fr" />
                  <Label htmlFor="fr">Français</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="ar" id="ar" />
                  <Label htmlFor="ar">العربية (RTL)</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="en" id="en" />
                  <Label htmlFor="en">English</Label>
                </div>
              </RadioGroup>
            </CardContent>
          </Card>

          {/* Notifications */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Bell className="w-5 h-5" />
                {language === 'ar' ? 'الإشعارات' : 'Notifications'}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">
                    {language === 'ar' ? 'إشعارات البريد الإلكتروني' : 'Notifications email'}
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {language === 'ar' 
                      ? 'تلقي تنبيهات عبر البريد الإلكتروني' 
                      : 'Recevez des alertes par email'}
                  </p>
                </div>
                <Switch defaultChecked />
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">
                    {language === 'ar' ? 'إشعارات push' : 'Notifications push'}
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {language === 'ar' 
                      ? 'تلقي إشعارات في المتصفح' 
                      : 'Recevez des notifications dans le navigateur'}
                  </p>
                </div>
                <Switch defaultChecked />
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">
                    {language === 'ar' ? 'Alertes de marché' : 'Alertes de marché'}
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {language === 'ar' 
                      ? 'Notifications pour les mouvements significatifs' 
                      : 'Notifications pour les mouvements significatifs'}
                  </p>
                </div>
                <Switch defaultChecked />
              </div>
            </CardContent>
          </Card>

          {/* Risk Profile */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Shield className="w-5 h-5" />
                {language === 'ar' ? 'ملف المخاطر' : 'Profil de risque'}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <RadioGroup defaultValue="moderate" className="space-y-3">
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="conservative" id="conservative" />
                  <Label htmlFor="conservative">
                    {language === 'ar' ? 'محافظ' : 'Conservateur'}
                  </Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="moderate" id="moderate" />
                  <Label htmlFor="moderate">
                    {language === 'ar' ? 'معتدل' : 'Modéré'}
                  </Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="aggressive" id="aggressive" />
                  <Label htmlFor="aggressive">
                    {language === 'ar' ? 'عدواني' : 'Agressif'}
                  </Label>
                </div>
              </RadioGroup>
            </CardContent>
          </Card>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Account */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <User className="w-5 h-5" />
                {language === 'ar' ? 'الحساب' : 'Compte'}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 bg-teal-100 dark:bg-teal-900/30 rounded-full flex items-center justify-center">
                  <User className="w-6 h-6 text-teal-600 dark:text-teal-400" />
                </div>
                <div>
                  <p className="font-medium">John Doe</p>
                  <p className="text-sm text-muted-foreground">john.doe@example.com</p>
                </div>
              </div>
              <Button variant="outline" className="w-full">
                {language === 'ar' ? 'Modifier le profil' : 'Modifier le profil'}
              </Button>
            </CardContent>
          </Card>

          {/* Data */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Download className="w-5 h-5" />
                {language === 'ar' ? 'Données' : 'Données'}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button variant="outline" className="w-full justify-start">
                <Download className="w-4 h-4 mr-2" />
                {language === 'ar' ? 'Exporter mes données' : 'Exporter mes données'}
              </Button>
              <Button variant="outline" className="w-full justify-start text-rose-600 hover:text-rose-700 hover:bg-rose-50">
                {language === 'ar' ? 'Supprimer mon compte' : 'Supprimer mon compte'}
              </Button>
            </CardContent>
          </Card>

          {/* Demo Mode */}
          <Card>
            <CardHeader>
              <CardTitle>Mode démo</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">Activer le mode démo</p>
                  <p className="text-sm text-muted-foreground">
                    Utiliser des données de test
                  </p>
                </div>
                <Switch />
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
