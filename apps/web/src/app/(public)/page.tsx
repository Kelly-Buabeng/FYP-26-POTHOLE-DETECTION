import Image from "next/image";
import { NextLink } from "@/features/publication/frame";
import { publicMetadata } from "@/features/publication/metadata";
import copy from "../../../messages/public.en-GH.json";
import accra from "../../../docs/design/accra.jpg";
export const metadata = publicMetadata("home");
export default function Home() {
  const home = copy.home;
  return (
    <>
      <section className="site-lead">
        <h1>
          {home.headline}
          <br />
          <span>{home.follow}</span>
        </h1>
        <div>
          <p>{home.intro}</p>
          <NextLink href="/auth/sign-in">Sign in to report</NextLink>
        </div>
      </section>
      <figure className="site-photo">
        <Image
          src={accra}
          alt="Aerial view of the sweeping ramps of Kwame Nkrumah Interchange in Accra"
          preload
          sizes="(min-width: 1590px) 1430px, (max-width: 600px) 150vw, 90vw"
        />
        <figcaption>
          <b>Kwame Nkrumah Interchange, Accra</b>
          <span>
            <a href="https://commons.wikimedia.org/wiki/File:Circle_the_Wonderland.jpg">
              Goldenwabbit · Circle the Wonderland
            </a>{" "}
            <span>
              Responsive crop ·{" "}
              <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>
            </span>
          </span>
        </figcaption>
      </figure>
      <section className="site-process" aria-label="How reporting will work">
        {home.steps.map(([title, text], i) => (
          <div key={title}>
            <small>0{i + 1}</small>
            <h2>{title}</h2>
            <p>{text}</p>
          </div>
        ))}
      </section>
      <section className="site-purpose">
        <h2>Keeping Ghana’s roads in good repair.</h2>
        <div>
          <p>
            Clearing a drain before the rains can help protect a road. When a section has already
            failed, crews need to know where to repair it and whether the repair holds.
          </p>
          <p>
            Neuvora is developing Roadwatch Ghana to connect what people see on their journeys with
            how authorities plan and check that work. Live reporting is still in development.
          </p>
          <div className="rw-actions">
            <NextLink href="/auth/register">Create a citizen account</NextLink>
            <NextLink href="/partnerships">Explore partnerships</NextLink>
          </div>
        </div>
      </section>
    </>
  );
}
