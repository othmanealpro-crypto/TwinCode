import NoteCarte from '@/components/NoteCarte';
import { useNotes } from '@/hooks/useNotes';
export default function Accueil() { const { lire } = useNotes(); return (<NoteCarte texte="x" />); }
