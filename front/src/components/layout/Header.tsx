import { Bell, User, Moon, Sun, Globe, Command } from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { SearchBar } from '@/components/ui-custom/SearchBar';
import { useTheme } from '@/contexts/ThemeContext';
import { useLanguage } from '@/contexts/LanguageContext';
import { cn } from '@/lib/utils';

interface HeaderProps {
  className?: string;
  onSearch?: (value: string) => void;
}

export function Header({ className, onSearch }: HeaderProps) {
  const { setTheme, resolvedTheme } = useTheme();
  const { language, setLanguage } = useLanguage();

  const unreadCount = 3;

  return (
    <header
      className={cn(
        "sticky top-0 z-30 h-16 bg-card/80 backdrop-blur-xl border-b border-border/50",
        "flex items-center justify-between px-6",
        className
      )}
    >
      {/* Left: Search */}
      <div className="flex-1 max-w-md">
        <SearchBar
          placeholder="Rechercher une valeur..."
          onChange={onSearch}
          className="w-full"
        />
      </div>

      {/* Right: Actions */}
      <div className="flex items-center gap-2">
        {/* Command Palette Button */}
        <Button
          variant="ghost"
          size="icon"
          className="hidden md:flex text-muted-foreground hover:text-foreground"
        >
          <Command size={18} />
        </Button>

        {/* Language Toggle */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className="text-muted-foreground hover:text-foreground"
            >
              <Globe size={18} />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem onClick={() => setLanguage('fr')}>
              <span className={cn(language === 'fr' && 'font-semibold')}>Français</span>
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => setLanguage('ar')}>
              <span className={cn(language === 'ar' && 'font-semibold')}>العربية</span>
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => setLanguage('en')}>
              <span className={cn(language === 'en' && 'font-semibold')}>English</span>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>

        {/* Theme Toggle */}
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setTheme(resolvedTheme === 'dark' ? 'light' : 'dark')}
          className="text-muted-foreground hover:text-foreground"
        >
          {resolvedTheme === 'dark' ? (
            <Sun size={18} />
          ) : (
            <Moon size={18} />
          )}
        </Button>

        {/* Notifications */}
        <Button
          variant="ghost"
          size="icon"
          className="relative text-muted-foreground hover:text-foreground"
        >
          <Bell size={18} />
          {unreadCount > 0 && (
            <span className="absolute top-1.5 right-1.5 w-4 h-4 bg-rose-500 text-white text-[10px] font-medium rounded-full flex items-center justify-center">
              {unreadCount}
            </span>
          )}
        </Button>

        {/* User Profile */}
        <Button
          variant="ghost"
          size="icon"
          className="ml-2"
        >
          <div className="w-8 h-8 bg-teal-100 dark:bg-teal-900/30 rounded-full flex items-center justify-center">
            <User size={16} className="text-teal-700 dark:text-teal-300" />
          </div>
        </Button>
      </div>
    </header>
  );
}
