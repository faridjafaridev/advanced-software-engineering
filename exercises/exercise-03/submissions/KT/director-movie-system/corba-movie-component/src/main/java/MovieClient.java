
import MovieModule.MovieService;
import MovieModule.MovieServiceHelper;

import org.omg.CORBA.ORB;

import java.nio.file.Files;
import java.nio.file.Path;

public class MovieClient {

    public static void main(String[] args) throws Exception {

        ORB orb = ORB.init(args, null);

        String ior = Files.readString(Path.of("movie.ior"));

        org.omg.CORBA.Object object =
            orb.string_to_object(ior);

        MovieService movie =
            MovieServiceHelper.narrow(object);

        System.out.println("Movie: " + movie.getMovie());

        System.out.println("Director: " + movie.getDirector());

        orb.shutdown(true);
    }
}
