import { useState, useEffect, useCallback } from 'react';
import {
  CommandDialog,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
  CommandSeparator,
} from '@/components/ui/command';
import {
  LayoutDashboard,
  TrendingUp,
  Bell,
  Briefcase,
  FlaskConical,
  Settings,
  Newspaper,
  LineChart,
  Shield,
  Plus,
  Play,
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { stocks } from '@/data/mockData';

interface CommandPaletteProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function CommandPalette({ open, onOpenChange }: CommandPaletteProps) {
  const navigate = useNavigate();
  const [search, setSearch] = useState('');

  const handleSelect = useCallback((path: string) => {
    navigate(path);
    onOpenChange(false);
    setSearch('');
  }, [navigate, onOpenChange]);

  // Keyboard shortcut
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        onOpenChange(!open);
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [open, onOpenChange]);

  const filteredStocks = stocks.filter(
    (stock) =>
      stock.ticker.toLowerCase().includes(search.toLowerCase()) ||
      stock.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <CommandDialog open={open} onOpenChange={onOpenChange}>
      <CommandInput
        placeholder="Tapez une commande ou recherchez..."
        value={search}
        onValueChange={setSearch}
      />
      <CommandList>
        <CommandEmpty>Aucun résultat trouvé.</CommandEmpty>

        {filteredStocks.length > 0 && (
          <CommandGroup heading="Valeurs">
            {filteredStocks.map((stock) => (
              <CommandItem
                key={stock.ticker}
                onSelect={() => handleSelect(`/analysis?ticker=${stock.ticker}`)}
              >
                <TrendingUp className="mr-2 h-4 w-4" />
                <span>{stock.ticker}</span>
                <span className="ml-2 text-muted-foreground">{stock.name}</span>
              </CommandItem>
            ))}
          </CommandGroup>
        )}

        <CommandSeparator />

        <CommandGroup heading="Navigation">
          <CommandItem onSelect={() => handleSelect('/')}>
            <LayoutDashboard className="mr-2 h-4 w-4" />
            <span>Vue d'ensemble</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/portfolio')}>
            <Briefcase className="mr-2 h-4 w-4" />
            <span>Portefeuille</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/alerts')}>
            <Bell className="mr-2 h-4 w-4" />
            <span>Alertes</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/news')}>
            <Newspaper className="mr-2 h-4 w-4" />
            <span>Actualités</span>
          </CommandItem>
        </CommandGroup>

        <CommandSeparator />

        <CommandGroup heading="Actions">
          <CommandItem onSelect={() => handleSelect('/alerts?action=create')}>
            <Plus className="mr-2 h-4 w-4" />
            <span>Créer une alerte</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/portfolio?action=trade')}>
            <Plus className="mr-2 h-4 w-4" />
            <span>Ajouter un trade</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/backtest?action=run')}>
            <Play className="mr-2 h-4 w-4" />
            <span>Lancer un backtest</span>
          </CommandItem>
        </CommandGroup>

        <CommandSeparator />

        <CommandGroup heading="Outils">
          <CommandItem onSelect={() => handleSelect('/lab')}>
            <FlaskConical className="mr-2 h-4 w-4" />
            <span>AI Lab</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/backtest')}>
            <LineChart className="mr-2 h-4 w-4" />
            <span>Backtest</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/compliance')}>
            <Shield className="mr-2 h-4 w-4" />
            <span>Conformité</span>
          </CommandItem>
          <CommandItem onSelect={() => handleSelect('/settings')}>
            <Settings className="mr-2 h-4 w-4" />
            <span>Paramètres</span>
          </CommandItem>
        </CommandGroup>
      </CommandList>
    </CommandDialog>
  );
}
