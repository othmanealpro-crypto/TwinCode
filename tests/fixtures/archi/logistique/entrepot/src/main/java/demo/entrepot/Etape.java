package demo.entrepot;
import jakarta.persistence.*;
@Entity
@Table(name = "etapes")
public class Etape {
    @Id @GeneratedValue private Long id;
    private String lieu;
    @ManyToOne private Colis colis;
}
