-- ============================================================
--  Données initiales NADA (arabe / français)
-- ============================================================

INSERT INTO settings (key, value_ar, value_fr) VALUES
('name',
 'جمعية ندى لتنمية الأسرة المغربية',
 'Association NADA pour le Développement de la Famille Marocaine'),
('founded', '2013', '2013'),
('mission',
 'جميعاً حتى تستعيد الأسرة أدوارها',
 'Ensemble, pour que la famille retrouve ses rôles'),
('about',
 'جمعية ندى لتنمية الأسرة المغربية هي جمعية مدنية تهتم بقضايا الأسرة المغربية، وتسعى إلى المساهمة في تنميتها وتقوية روابطها، من خلال برامج ومشاريع اجتماعية وتربوية وتعليمية وتضامنية، تستهدف مختلف فئات المجتمع، وخاصة الفئات في وضعية هشة.',
 'L''Association NADA pour le Développement de la Famille Marocaine est une association civile qui s''intéresse aux questions de la famille marocaine. Elle contribue à son développement et au renforcement de ses liens à travers des programmes et projets sociaux, éducatifs, pédagogiques et solidaires, destinés à toutes les catégories de la société, en particulier les personnes en situation de vulnérabilité.'),
('history',
 'تأسست جمعية ندى لتنمية الأسرة المغربية سنة 2013، ومنذ تأسيسها وهي تعمل على تحقيق أهدافها المسطرة في قانونها الأساسي، وتسعى إلى البحث عن الوسائل الكفيلة بتنفيذ رؤيتها واستراتيجيتها، بمشاركة أعضائها والمتعاطفين معها، من أجل أداء واجبها تجاه المجتمع ومساعدة الأسرة على استعادة أدوارها.',
 'Fondée en 2013, l''Association NADA œuvre depuis sa création à atteindre les objectifs fixés dans ses statuts. Elle recherche les moyens de mettre en œuvre sa vision et sa stratégie, avec la participation de ses membres et sympathisants, afin d''accomplir son devoir envers la société et d''aider la famille à retrouver ses rôles.'),
('contact_info',
 'يمكن التواصل معنا من خلال زيارة مقر الجمعية أو التواصل المباشر مع إدارة الجمعية.',
 'Vous pouvez nous contacter en visitant le siège de l''association ou en vous adressant directement à son administration.');

INSERT INTO goals (text_ar, text_fr, icon, position) VALUES
('المساهمة في توثيق الروابط الأسرية وتنميتها في إطار القيم المغربية الأصيلة.',
 'Contribuer à consolider et développer les liens familiaux dans le cadre des valeurs marocaines authentiques.', 'family', 1),
('المساهمة في رفع المستوى التعليمي والتربوي لدى الأسرة.',
 'Contribuer à élever le niveau éducatif et pédagogique de la famille.', 'book', 2),
('المساهمة في إعداد المرأة والطفل والشاب لاستشعار المسؤولية في الحياة.',
 'Préparer la femme, l''enfant et le jeune à prendre conscience de leurs responsabilités dans la vie.', 'compass', 3),
('التمكين الاجتماعي والاقتصادي للمرأة والشاب.',
 'L''autonomisation sociale et économique de la femme et des jeunes.', 'rise', 4),
('ربط صلات التعاون مع مختلف المؤسسات والجمعيات ذات الاهتمام المشترك، وإقامة شراكات وطنية ودولية واتحادات مع مختلف الفعاليات الجمعوية.',
 'Établir des liens de coopération avec les institutions et associations partageant les mêmes intérêts, et nouer des partenariats nationaux et internationaux avec les acteurs associatifs.', 'link', 5);

INSERT INTO target_groups (name_ar, name_fr, icon, position) VALUES
('الأطفال الأيتام', 'Les enfants orphelins', 'child', 1),
('الأرامل', 'Les veuves', 'woman', 2),
('الطلبة', 'Les étudiants', 'grad', 3),
('الأسر المعوزة', 'Les familles démunies', 'home', 4),
('الشباب', 'Les jeunes', 'users', 5),
('النساء', 'Les femmes', 'woman', 6);

INSERT INTO projects (slug, title_ar, title_fr, description_ar, description_fr, icon, color, position) VALUES
('yatim', 'مشروع اليتيم', 'Projet Al-Yatim (Orphelin)',
 'يهدف إلى رعاية الأطفال الأيتام ومواكبتهم، والمساهمة في تلبية احتياجاتهم الاجتماعية والتربوية والتعليمية، من خلال نظام الكفالة والدعم.',
 'Il vise à prendre en charge et accompagner les enfants orphelins, et à répondre à leurs besoins sociaux, éducatifs et scolaires, à travers un système de parrainage (kafala) et de soutien.',
 'child', '#1f9d55', 1),
('tamayouz', 'مشروع تميز', 'Projet Tamayouz (Excellence)',
 'مشروع تربوي وتعليمي يستهدف الطلبة، ويهدف إلى دعم مسارهم الدراسي وتنمية مهاراتهم، من خلال حصص الدعم والتكوين في اللغات والإعلاميات والذكاء الاصطناعي.',
 'Un projet éducatif destiné aux étudiants, qui soutient leur parcours scolaire et développe leurs compétences grâce à des cours de soutien et des formations en langues, en informatique et en intelligence artificielle.',
 'grad', '#2b7fd6', 2),
('iskan-aramil', 'مشروع إسكان الأرامل', 'Projet Logement des Veuves',
 'مشروع اجتماعي يهدف إلى مساعدة الأرامل وتحسين ظروف عيشهن، من خلال المساهمة في توفير السكن والدعم الاجتماعي.',
 'Un projet social qui aide les veuves et améliore leurs conditions de vie, en contribuant à leur fournir un logement et un accompagnement social.',
 'home', '#c58b1a', 3),
('chabab-alkhair', 'مشروع شباب الخير', 'Projet Chabab Al-Khair (Jeunes du Bien)',
 'مشروع يهدف إلى تأطير الشباب وتشجيعهم على العمل التطوعي والمشاركة في المبادرات التضامنية والاجتماعية وخدمة المجتمع.',
 'Un projet qui encadre les jeunes et les encourage au bénévolat, à la participation aux initiatives solidaires et sociales et au service de la communauté.',
 'users', '#7a4fc9', 4);

INSERT INTO activities (title_ar, title_fr, icon, position) VALUES
('الأنشطة التربوية والتعليمية لفائدة الأطفال والطلبة.', 'Activités éducatives et pédagogiques pour les enfants et les étudiants.', 'book', 1),
('دروس الدعم والتقوية في اللغات والمواد التعليمية.', 'Cours de soutien et de renforcement en langues et matières scolaires.', 'pen', 2),
('دورات وورشات تكوينية في مجال الإعلاميات والذكاء الاصطناعي.', 'Formations et ateliers en informatique et intelligence artificielle.', 'chip', 3),
('لقاءات تواصلية وتوعوية لفائدة النساء.', 'Rencontres de communication et de sensibilisation pour les femmes.', 'chat', 4),
('أنشطة ثقافية وتربوية ودينية.', 'Activités culturelles, éducatives et religieuses.', 'moon', 5),
('أنشطة تضامنية واجتماعية لفائدة الأسر المعوزة والأرامل والأيتام.', 'Actions solidaires et sociales pour les familles démunies, les veuves et les orphelins.', 'heart', 6),
('ورشات في الأعمال اليدوية والمهارات الحياتية.', 'Ateliers de travaux manuels et de compétences de vie.', 'hand', 7),
('أنشطة موجهة للشباب لتنمية قدراتهم ومهاراتهم.', 'Activités destinées aux jeunes pour développer leurs capacités et compétences.', 'rise', 8);

INSERT INTO services (title_ar, title_fr, icon, position) VALUES
('المساعدة الاجتماعية للأسر المعوزة.', 'Aide sociale aux familles démunies.', 'home', 1),
('دعم الأيتام من خلال الكفالة والمواكبة.', 'Soutien aux orphelins par le parrainage et l''accompagnement.', 'child', 2),
('تقديم المساعدات للأرامل.', 'Aides aux veuves.', 'woman', 3),
('توفير الدعم الدراسي والتربوي للطلبة.', 'Soutien scolaire et éducatif aux étudiants.', 'grad', 4),
('تنظيم دورات تكوينية لفائدة الشباب والنساء.', 'Organisation de formations pour les jeunes et les femmes.', 'chip', 5),
('المساهمة في التمكين الاجتماعي والاقتصادي للمرأة والشباب.', 'Contribution à l''autonomisation sociale et économique des femmes et des jeunes.', 'rise', 6),
('تنظيم مبادرات تضامنية وتوزيع المساعدات حسب الإمكانيات والحاجيات.', 'Initiatives solidaires et distribution d''aides selon les moyens et les besoins.', 'heart', 7);
