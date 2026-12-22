package demo.entrepot;
import jakarta.persistence.*;
import java.util.List;
@Entity
public class Colis {
    @Id @GeneratedValue private Long id;
    private double poids;
    @Embedded private Adresse destination;
    @OneToMany(mappedBy = "colis") private List<Etape> etapes;
}
