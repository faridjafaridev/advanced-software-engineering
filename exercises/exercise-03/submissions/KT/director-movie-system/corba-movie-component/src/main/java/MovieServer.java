
import MovieModule.MovieServicePOA;
import org.omg.CORBA.ORB;
import org.omg.PortableServer.POA;

import java.nio.file.Files;
import java.nio.file.Path;

public class MovieServer {

    static class MovieServiceImpl extends MovieServicePOA {

        public String getMovie() {
            return "Interstellar";
        }

        public String getDirector() {
            return "Christopher Nolan";
        }
    }

    public static void main(String[] args) throws Exception {

        ORB orb = ORB.init(args, null);

        POA rootPOA = POA.class.cast(
            orb.resolve_initial_references("RootPOA")
        );

        MovieServiceImpl service = new MovieServiceImpl();

        rootPOA.the_POAManager().activate();

        org.omg.CORBA.Object reference =
            rootPOA.servant_to_reference(service);

        String ior = orb.object_to_string(reference);

        Files.writeString(Path.of("movie.ior"), ior);

        System.out.println("CORBA Movie Server is running!");

        orb.run();
    }
}
